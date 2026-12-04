"""Assign residential frontage and measure the geography of actual collection work."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
import json

import numpy as np
from ortools.sat.python import cp_model
from shapely.geometry import LineString, MultiPoint, Point, shape
from shapely.strtree import STRtree

from partition_app.geography import FORWARD, GEO_DIR, major_speed_boundary, project
from .roads import normalized


def whole_sections(cfg):
    return cfg.get('territory_policy') == 'whole_sections'

def protect_blocks(cfg):
    return cfg.get('territory_policy') in ('whole_sections', 'productive_blocks')


def collection_span_km(stops):
    """Straight-line distance between the two most widely separated serviced properties."""
    if len(stops)<2:
        return 0.
    x,y=FORWARD.transform([s['Longitude'] for s in stops],[s['Latitude'] for s in stops])
    hull=MultiPoint(np.column_stack((x,y))).convex_hull
    outer=np.array(hull.exterior.coords if hull.geom_type=='Polygon' else hull.coords)
    return round(max(np.linalg.norm(outer-p,axis=1).max() for p in outer)/1000,3)


class NoMeasuredDay(ValueError):
    def __init__(self, sections, stream):
        self.sections = sections
        self.stream = stream
        super().__init__(f"No measured {stream} load plan within receiver hours for " + ', '.join(sorted(sections)))


def residential_blocks(groups, roads):
    """Opposing curbs of a finite road edge, including paired local carriageways."""
    used = {g.get('road_id') for g in groups}
    blocks = {}
    divided = defaultdict(list)
    for road in roads:
        edge = road['id']
        if edge not in used:
            continue
        tags = road['tags']
        if tags.get('highway') in {'motorway', 'trunk', 'motorway_link', 'trunk_link'} or major_speed_boundary(tags):
            continue
        blocks[edge] = edge
        one_way = tags.get('oneway')
        if road['name'] and one_way in {'yes', '1', 'true', '-1'}:
            coords = road['coords'][::-1] if one_way == '-1' else road['coords']
            divided[normalized(road['name'])].append((edge, project(LineString(coords))))

    for sections in divided.values():
        matches = []
        for (a, left), (b, right) in combinations(sections, 2):
            # Both ends must face the opposite way on the same block. Short
            # connector arms and consecutive same-name blocks fail this test.
            reverse = max(Point(left.coords[0]).distance(Point(right.coords[-1])),
                          Point(left.coords[-1]).distance(Point(right.coords[0])))
            forward = min(Point(left.coords[0]).distance(Point(right.coords[0])),
                          Point(left.coords[-1]).distance(Point(right.coords[-1])))
            if reverse >= forward or reverse > 50 or min(left.length, right.length) < 2 * reverse:
                continue
            gap = max(first.interpolate(t, normalized=True).distance(other)
                      for first, other in ((left, right), (right, left)) for t in (.25, .5, .75))
            # A landscaped median can widen mid-block although the two
            # carriageways meet at the same pair of junctions.
            if gap <= min(50., min(left.length,right.length) / 4):
                matches.append((gap, reverse, a, b))
        paired = set()
        for _, _, a, b in sorted(matches):
            if a not in paired and b not in paired:
                blocks[a] = blocks[b] = min(a, b)
                paired.update((a, b))
    return blocks


def assign_frontages(partition, groups, blocks, capacities):
    """Keep actual passes intact. Move only to a section already serving that block."""
    features = partition['areas']['features']
    kinds = {f['id']: f['properties']['pickup_type'] for f in features}
    sizes = Counter()
    frontages = defaultdict(list)
    for group in groups:
        section = group['section']
        sizes[section] += group['count']
        if group.get('road_id') in blocks:
            frontages[kinds[section], blocks[group['road_id']]].append(group)
    cross = []
    for (kind, block), passes in frontages.items():
        counts = Counter()
        for g in passes:
            counts[g['section']] += g['count']
        if len(counts) > 1:
            cross.append((kind, block, passes, counts))
    if not cross:
        return []
    cross.sort(key=lambda item: (item[0], item[1]))
    # Decide all shared blocks together. Moving one boundary row can release
    # the headroom needed by its neighbour. Splitting every block as originally
    # assigned is always a capacity-safe feasible starting point.
    model = cp_model.CpModel()
    changes = defaultdict(list)
    choices = []
    split = []
    moved = []
    for k, (_, _, _, counts) in enumerate(cross):
        total = sum(counts.values())
        retain = model.NewBoolVar(f'original_{k}')
        options = {s: model.NewBoolVar(f'frontage_{k}_{s}') for s in sorted(counts)}
        model.AddExactlyOne([retain, *options.values()])
        model.AddHint(retain, 1)
        for s, var in options.items():
            changes[s].append(total * var - counts[s] * (1-retain))
            moved.append((total - counts[s]) * var)
            model.AddHint(var, 0)
        choices.append(options)
        split.append(retain)
    for s, terms in changes.items():
        model.Add(sizes[s] + sum(terms) <= capacities[kinds[s]])
    model.Minimize((1 + sum(sum(v.values()) for _,_,_,v in cross)) * sum(split) + sum(moved))
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = 5
    status = solver.Solve(model)
    feasible = status in (cp_model.FEASIBLE, cp_model.OPTIMAL)
    audit = []
    changed = set()
    for (kind, block, passes, counts), options in zip(cross, choices):
        owner = next((s for s,var in options.items() if feasible and solver.Value(var)),None)
        row = {'block': block, 'equipment': kind, 'roads': sorted({g['road_id'] for g in passes}),
               'street': passes[0]['road_name'], 'addresses_by_work_area': dict(counts)}
        if owner is not None:
            row['owner'] = owner
            changed.update(counts)
            for g in passes:
                sizes[g['section']] -= g['count']
                sizes[owner] += g['count']
                g['section'] = owner
        else:
            row['constraint'] = 'The capacity-constrained frontage assignment retained the original work areas.'
            row['search_status'] = solver.StatusName(status)
        audit.append(row)
    if changed:
        update_work_areas(partition,groups,changed)
    return audit


def update_work_areas(partition,groups,changed):
    owner = {i:g['section'] for g in groups for i in g['members']}
    for p in partition['points']:
        p['section'] = owner[p['id']]
    occupied = set(owner.values())
    partition['areas']['features'] = [f for f in partition['areas']['features'] if f['id'] in occupied]
    for f in partition['areas']['features']:
        if f['id'] in changed:
            f['properties']['frontage_adjusted'] = True


def avoid_subdivisions(partition, groups, blocks, capacities, required):
    """Try legal boundary-block ownership before commissioning a new divider."""
    kinds = {f['id']:f['properties']['pickup_type'] for f in partition['areas']['features']}
    sizes = Counter()
    participants = defaultdict(set)
    for g in groups:
        area = g['section']
        sizes[area] += g['count']
        if g.get('road_id') in blocks:
            participants[kinds[area],blocks[g['road_id']]].add(area)
    oversized = {s for s,n in sizes.items() if n>capacities[kinds[s]]}
    neighbours = defaultdict(set)
    for owners in participants.values():
        if len(owners)>1:
            for area in owners:
                neighbours[area].update(owners)
    changed=set()
    audit=[]
    while oversized:
        start=min(oversized)
        component={start}
        pending=[start]
        while pending:
            new=neighbours[pending.pop()]-component
            component.update(new)
            pending.extend(new)
        oversized-=component
        if len(component)<2 or any(s==q or q.startswith(s+'-') for s in component for q in required):
            continue
        original=[g for g in groups if g['section'] in component]
        trial=[dict(g) for g in original]
        # Trial ownership never changes parcel geometry or any actual pickup.
        trial_partition={'points':[],'areas':{'features':[
            {'id':s,'properties':{'pickup_type':kinds[s]}} for s in sorted(component)]}}
        assignments=assign_frontages(trial_partition,trial,blocks,capacities)
        remaining=Counter()
        for g in trial:
            remaining[g['section']]+=g['count']
        if any(n>capacities[kinds[s]] for s,n in remaining.items()):
            continue
        for g,new in zip(original,trial):
            if g['section']!=new['section']:
                changed.update((g['section'],new['section']))
                g['section']=new['section']
        audit.extend({**row,'stage':'before_subdivision'} for row in assignments)
    if changed:
        update_work_areas(partition,groups,changed)
    return audit


@cache
def neighbourhood_index():
    rows = json.loads((GEO_DIR / 'neighbourhoods.json').read_bytes())
    return STRtree([shape(r['location']) for r in rows]), [r['name'] for r in rows]


class CollectionGeography:
    """Sums and distances use this equipment's properties, including boundary transfers."""
    def __init__(self, points, ids):
        self.sections = {}
        by_section = defaultdict(list)
        locations, names = neighbourhood_index()
        for p in points:
            if p['section'] in ids:
                by_section[p['section']].append((p['lon'], p['lat']))
        for section, lonlat in by_section.items():
            xy = np.column_stack(FORWARD.transform(*zip(*lonlat)))
            centre = xy.mean(axis=0)
            radius = float(np.percentile(np.linalg.norm(xy - centre, axis=1), 90))
            matches = locations.query([Point(coord) for coord in lonlat], predicate='intersects')
            communities = frozenset(names[i] for i in matches[1])
            self.sections[section] = (len(xy), centre, radius, communities, STRtree([Point(p) for p in xy]))
        self.measured = {}
        self.pairs = {}

    def pair(self, a, b):
        key = tuple(sorted((a,b)))
        if key not in self.pairs:
            n, ca, ra, _, ta = self.sections[a]
            m, cb, rb, _, tb = self.sections[b]
            if n > m:
                ta, tb = tb, ta
            _, distances = tb.query_nearest(ta.geometries, return_distance=True, all_matches=False)
            gap = float(distances.min())
            centres = float(np.linalg.norm(ca-cb))
            # Measure excess separation beyond both ordinary populated footprints.
            # One city block of slack accommodates a street or park between neighbours.
            excess = max(0., centres - ra - rb - 120., gap - 120.)
            self.pairs[key] = (round(excess), centres)
        return self.pairs[key]

    def measure(self, members):
        key = frozenset(members)
        if key not in self.measured:
            rows = [self.sections[s] for s in sorted(key)]
            communities = set().union(*(r[3] for r in rows))
            count = sum(r[0] for r in rows)
            centre = sum(r[0] * r[1] for r in rows) / count
            # Added sum of squared collection distances, vehicle-independent
            # within-section spread cancels when comparing exact covers.
            inertia = round(sum(n * float(np.dot(c-centre,c-centre)) for n,c,*_ in rows) / 10000)
            remaining = set(key)
            connected = {min(remaining)}
            remaining -= connected
            excess = 0
            while remaining:
                (gap,_), nxt = min((self.pair(a,b),b) for a in connected for b in remaining)
                excess += gap
                connected.add(nxt)
                remaining.remove(nxt)
            self.measured[key] = {'community_count': len(communities), 'collection_gap_m': excess,
                                  'added_collection_spread': inertia}
        return self.measured[key]
