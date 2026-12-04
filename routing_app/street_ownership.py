"""Score service continuity along connected streets between substantial cross streets."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import cos, hypot, radians

import numpy as np
from ortools.sat.python import cp_model
from shapely import delaunay_triangles
from shapely.geometry import LineString, MultiPoint
from shapely.strtree import STRtree

from partition_app.geography import FORWARD, major_speed_boundary, project
from .roads import normalized


def substantial_road(tags):
    return major_speed_boundary(tags) or tags.get('highway', '').removesuffix('_link') in {
        'motorway', 'trunk', 'primary', 'secondary', 'tertiary'}


def street_runs(roads):
    """Follow shared network nodes. A grade-separated crossing has no shared node."""
    named = {}
    junctions = defaultdict(list)
    dividers = defaultdict(list)
    bridge_ends = set()
    for road in roads:
        if not road.get('nodes'):
            continue
        name = normalized(road.get('name') or '')
        ends = (road['nodes'][0], road['nodes'][-1])
        for side,node in enumerate(ends):
            if substantial_road(road['tags']):
                vector=None
                if road.get('coords'):
                    end,other=(road['coords'][0],road['coords'][1]) if side==0 else (road['coords'][-1],road['coords'][-2])
                    x,y=(other[0]-end[0])*cos(radians(end[1])),other[1]-end[1]
                    length=hypot(x,y)
                    if length:vector=(x/length,y/length)
                dividers[node].append((name,vector))
            if name:
                junctions[name, node].append(road['id'])
                if any(road['tags'].get(tag) in ('yes','viaduct','culvert') for tag in ('bridge','tunnel')):
                    bridge_ends.add((name,node))
        if name:
            named[road['id']] = name, ends
    runs = {}
    for edge in sorted(named):
        if edge in runs:
            continue
        runs[edge] = edge
        queue = [edge]
        while queue:
            name, nodes = named[queue.pop()]
            for node in nodes:
                crossing=[direction for other,direction in dividers.get(node,()) if other!=name]
                through=any(a is None or b is None or (a[0]*b[0]+a[1]*b[1])<-.3 for a,b in combinations(crossing,2))
                if through or (name,node) in bridge_ends:
                    continue
                for other in junctions[name, node]:
                    if other not in runs:
                        runs[other] = edge
                        queue.append(other)
    return runs


class StreetOwnership:
    """Score one extra driver per run and the number of homes in its smaller pieces."""
    def __init__(self, groups, equipment):
        self.areas = defaultdict(Counter)
        self.totals = Counter()
        for g in groups:
            run = g.get('street_run')
            if run:
                key = equipment[g['section']], run
                self.areas[g['section']][key] += g['count']
                self.totals[key] += g['count']
        self.cost = lru_cache(maxsize=16384)(self._cost)

    def _cost(self, members):
        counts = Counter()
        for area in members:
            counts.update(self.areas.get(area, {}))
        return sum(self.share_cost(n, self.totals[run]) for run, n in counts.items())

    @staticmethod
    def share_cost(n, total):
        # Completed runs cost zero. Charge even a two-house handoff, and give
        # additional weight to long runs divided between several drivers.
        return 0 if n == 0 or n == total else 45 + min(n, total-n, 100)


class FrontageExchange:
    """Propose connected exchanges across the actual pickup frontage of two trucks."""
    def __init__(self, groups, anchors, roads, parcels=(), barriers=()):
        self.groups = groups
        self.index = {g['id']: i for i, g in enumerate(groups)}
        self.weights = np.array([g['count'] for g in groups])
        self.xy = np.array([np.mean(np.column_stack(FORWARD.transform(
            *zip(*(anchors[i]['original'] for i in g['members'])))), axis=0) for g in groups])
        self.runs = [g.get('street_run') for g in groups]
        self.near = []
        # No citywide road-name or compass-direction rule. Physical separators
        # weaken contact only where they actually cross two local frontages.
        major = STRtree([project(LineString(r['coords'])) for r in roads if substantial_road(r['tags'])])
        barriers = STRtree(list(barriers))
        self.site = []
        for g in groups:
            keys = {('edge', g.get('frontage_block', g['road_id']))}
            for i in g['members']:
                keys.add(('property', tuple(anchors[i]['original'])))
                if parcels and i in parcels:
                    keys.add(('parcel', parcels[i]))
            self.site.append(keys)
        sites, inverse = np.unique(self.xy, axis=0, return_inverse=True)
        owners = defaultdict(list)
        for i, ix in enumerate(inverse):
            owners[int(ix)].append(i)
        edges = set()
        if len(sites) >= 3:
            lookup = {tuple(point):i for i,point in enumerate(sites)}
            links = delaunay_triangles(MultiPoint(sites), only_edges=True)
            for line in getattr(links,'geoms',()):
                edges.add(tuple(sorted((lookup[line.coords[0]],lookup[line.coords[-1]]))))
        # Collinear street grids and coincident collection passes also have neighbours.
        if not edges:
            edges.update(zip(range(len(sites)-1), range(1, len(sites))))
        for indices in owners.values():
            self.near.extend((a, b, 25) for a,b in zip(indices,indices[1:]))
        for a, b in sorted(edges):
            distance = float(np.linalg.norm(sites[a]-sites[b]))
            if distance > 230:
                continue
            connection = LineString([sites[a], sites[b]])
            if len(barriers.query(connection, predicate='intersects')):
                continue
            strength = max(1, round(22*(1-distance/250)))
            if len(major.query(connection, predicate='crosses')):
                strength = 1
            for u in owners[a]:
                for v in owners[b]:
                    self.near.append((u, v, strength))

    def pairs(self, owners):
        shared = defaultdict(Counter)
        for i, run in enumerate(self.runs):
            if run:
                shared[run][owners[i]] += self.weights[i]
        scores = Counter()
        for counts in shared.values():
            for a, b in combinations(sorted(counts), 2):
                scores[a,b] += 45 + min(counts[a],counts[b],100)
        for i,j,w in self.near:
            if owners[i] != owners[j]:
                scores[tuple(sorted((owners[i], owners[j])))] += w/8
        return sorted(scores, key=lambda p:(-scores[p], p))

    def proposals(self, owners, pair, maximum, target, kind, seconds=2):
        from .optimizer import workload_penalty
        selected = [i for i, owner in enumerate(owners) if owner in pair]
        if not selected:
            return []
        original = {i: int(owners[i] == pair[1]) for i in selected}
        roots = {i:i for i in selected}
        def root(i):
            while roots[i] != i:
                roots[i] = roots[roots[i]]
                i = roots[i]
            return i
        keys = {}
        for i in selected:
            for key in self.site[i] | ({('run',self.runs[i])} if self.runs[i] else set()):
                if key in keys:
                    roots[root(i)] = root(keys[key])
                else:
                    keys[key] = i
        clusters = defaultdict(list)
        for i in selected:
            clusters[root(i)].append(i)
        if len(clusters)<2:
            return []
        sizes = {a:int(self.weights[m].sum()) for a,m in clusters.items()}
        self.last_search = {'clusters':len(clusters),'largest':max(sizes.values()),'attempts':[]}
        total = sum(sizes.values())
        low = max(1,total-maximum)
        high = min(maximum,total-1)
        if low>high or max(sizes.values())>maximum:
            return []
        edges = Counter()
        for i,j,w in self.near:
            if i in original and j in original and root(i)!=root(j):
                edges[tuple(sorted((root(i),root(j))))] += w
        # A private or remote cul-de-sac with no shared local component
        # cannot be offered to the other driver on a centroid distance alone.
        graph = {a:set() for a in clusters}
        for a,b in edges:
            graph[a].add(b)
            graph[b].add(a)
        def components(nodes):
            todo = set(nodes)
            result = []
            while todo:
                reached = {min(todo)}
                stack = list(reached)
                while stack:
                    new = (graph[stack.pop()] & todo) - reached
                    reached.update(new)
                    stack.extend(new)
                todo -= reached
                result.append(reached)
            return result
        model = cp_model.CpModel()
        assign = {a:model.NewBoolVar(f'owner_{a}') for a in clusters}
        flipped = {}
        for a,m in clusters.items():
            numbers = Counter()
            for i in m:
                numbers[original[i]] += int(self.weights[i])
            flipped[a] = numbers[0]*assign[a] + numbers[1]*(1-assign[a])
            model.AddHint(assign[a], int(numbers[1]>numbers[0]))
        model.Add(sum(flipped.values()) <= total//2)
        mutable = []
        for component in components(clusters):
            present = {original[i] for a in component for i in clusters[a]}
            if len(present)==1:
                for a in component:
                    model.Add(assign[a] == next(iter(present)))
            else:
                mutable.append(component)
        if not mutable:
            return []
        for component in mutable:
            capacity = len(component)
            links = [(a,b) for a in sorted(component) for b in sorted(graph[a] & component)]
            for side in (0,1):
                supply = {}
                inflow = defaultdict(list)
                outflow = defaultdict(list)
                sources = []
                for a in sorted(component):
                    selected_here = assign[a] if side else 1-assign[a]
                    source = model.NewBoolVar(f'source_{a}_{side}')
                    supply[a] = model.NewIntVar(0,capacity,f'supply_{a}_{side}')
                    model.Add(source <= selected_here)
                    model.Add(supply[a] <= capacity*source)
                    sources.append(source)
                model.Add(sum(sources)<=1)
                for a,b in links:
                    flow = model.NewIntVar(0,capacity,f'connected_{a}_{b}_{side}')
                    model.Add(flow <= capacity*(assign[b] if side else 1-assign[b]))
                    model.Add(flow <= capacity*(assign[a] if side else 1-assign[a]))
                    inflow[b].append(flow)
                    outflow[a].append(flow)
                for a in component:
                    model.Add(supply[a]+sum(inflow[a])-sum(outflow[a]) == (assign[a] if side else 1-assign[a]))
        boundary = []
        for (a,b), weight in edges.items():
            cut = model.NewBoolVar(f'cut_{a}_{b}')
            model.AddAbsEquality(cut, assign[a]-assign[b])
            boundary.append(weight*cut)
        n = model.NewIntVar(low,high,'addresses')
        model.Add(n == sum(sizes[a]*assign[a] for a in clusters))
        # A compact, piecewise-linear workload approximation is sufficient to
        # generate alternatives. Their full calibrated workload is priced afterwards.
        knots = sorted({low,high,*range(low,high+1,20)})
        def burden(k):
            return workload_penalty(k,target,kind)+workload_penalty(total-k,target,kind)
        penalty = model.NewIntVar(0,2+max(burden(low),burden(high)),'workload')
        for a,b in zip(knots,knots[1:]):
            model.Add((b-a)*penalty >= (b-a)*burden(a)+(burden(b)-burden(a))*(n-a))
        old_min = min(sum(int(self.weights[i]) for i in selected if original[i]==side) for side in (0,1))
        loss = model.NewIntVar(0, maximum, 'new_small_day')
        model.AddMaxEquality(loss,[0,old_min-n,old_min-(total-n)])
        solver = cp_model.CpSolver()
        solver.parameters.num_workers = 1
        solver.parameters.max_time_in_seconds = seconds
        proposals = []
        for stability in (18, 5, 0):
            model.Minimize(12*sum(boundary) + 3*penalty + sum(flipped.values()) + stability*loss)
            status = solver.Solve(model)
            self.last_search['attempts'].append(solver.StatusName(status))
            if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                break
            label = {a:solver.Value(v) for a,v in assign.items()}
            changes = {self.groups[i]['id']:pair[label[a]] for a,m in clusters.items() for i in m}
            if any(changes[self.groups[i]['id']] != owners[i] for i in selected):
                proposals.append(changes)
            model.AddBoolOr([v if not label[a] else v.Not() for a,v in assign.items()])
        return proposals
