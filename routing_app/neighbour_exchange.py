"""Reassign connected service frontages among neighbouring trucks of one equipment class."""
from collections import Counter, defaultdict, deque
from math import hypot

import numpy as np
from ortools.sat.python import cp_model

from .optimizer import workload_penalty


def components(nodes, neighbours):
    remaining = set(nodes)
    while remaining:
        start = min(remaining)
        reached = {start}
        queue = [start]
        while queue:
            found = (neighbours[queue.pop()] & remaining) - reached
            reached.update(found)
            queue.extend(found)
        remaining -= reached
        yield reached


class NeighbourExchange:
    def __init__(self, graph, original, neighbourhoods, alley_pairs=()):
        self.graph = graph
        self.original = original
        parent = list(range(len(original)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        run_owners = defaultdict(set)
        for run, owner in zip(graph.runs, original):
            if run:
                run_owners[run].add(owner)
        shared_keys = {}
        for i, keys in enumerate(graph.site):
            keys = set(keys)
            run = graph.runs[i]
            if run and len(run_owners[run]) == 1:
                keys.add(('intact_run', run))
            for key in keys:
                if key in shared_keys:
                    parent[root(i)] = root(shared_keys[key])
                else:
                    shared_keys[key] = i
        self.units = defaultdict(list)
        self.unit = [root(i) for i in range(len(parent))]
        self.paired_banks = {tuple(sorted((self.unit[a],self.unit[b]))) for a,b in alley_pairs
                             if original[a]==original[b] and self.unit[a]!=self.unit[b]}
        for i, u in enumerate(self.unit):
            self.units[u].append(i)
        self.size = {u: int(graph.weights[m].sum()) for u,m in self.units.items()}
        self.xy = {u: np.average(graph.xy[m], axis=0, weights=graph.weights[m]) for u,m in self.units.items()}
        self.communities = neighbourhoods
        self.district = {}
        for u,m in self.units.items():
            counts = Counter()
            for i in m:
                counts.update(neighbourhoods[i])
            self.district[u] = counts
        self.roads = defaultdict(Counter)
        for i,run in enumerate(graph.runs):
            if run:
                self.roads[run][self.unit[i]] += int(graph.weights[i])
        self.edges = Counter()
        self.neighbours = {u:set() for u in self.units}
        for i,j,w in graph.near:
            a,b = self.unit[i],self.unit[j]
            if a != b:
                self.edges[tuple(sorted((a,b)))] += w
                if w > 1:
                    self.neighbours[a].add(b)
                    self.neighbours[b].add(a)
        self.local_components = list(components(self.units,self.neighbours))

    def measures(self, labels):
        totals = defaultdict(Counter)
        positions = defaultdict(list)
        for i,owner in enumerate(labels):
            totals[owner].update(self.communities[i])
            positions[owner].append(i)
        dispersion = 0
        for indices in positions.values():
            xy = self.graph.xy[indices]
            weights = self.graph.weights[indices]
            centre = np.average(xy,axis=0,weights=weights)
            dispersion += np.average(np.linalg.norm(xy-centre,axis=1),weights=weights)*sum(weights)/1000
        community_cost = sum(min(70,n) for district in totals.values() for n in district.values())
        owners = {u:Counter({}) for u in self.units}
        for i,l in enumerate(labels):
            owners[self.unit[i]][l] += int(self.graph.weights[i])
        pieces = defaultdict(list)
        for region in self.local_components:
            present = set().union(*(owners[u] for u in region))
            for label in present:
                groups = [u for u in region if label in owners[u]]
                for piece in components(groups,self.neighbours):
                    pieces[label].append((sum(owners[u][label] for u in piece),len(present)>1))
        islands=[n for owned in pieces.values() for n,contested in sorted(owned,reverse=True)[1:] if contested]
        return {'separate_pieces':len(islands),'outlying_piece_addresses':sum(min(120,n) for n in islands),
                'community_fragments':community_cost,'address_km_from_centre':round(dispersion,2)}

    def remote_pieces(self, clocks, preferred):
        """Offer a late driver's detached work when the same region already has another driver."""
        pieces=defaultdict(list)
        for region in self.local_components:
            owners={self.original[i] for u in region for i in self.units[u]}
            for o in owners:
                nodes={u for u in region if all(self.original[i]==o for i in self.units[u])}
                for part in components(nodes,self.neighbours):
                    pieces[o].append((sum(self.size[u] for u in part),part,len(owners)>1))
        ranked=[]
        for o,parts in pieces.items():
            if clocks[o][0]<=preferred or len(parts)<2:
                continue
            parts.sort(key=lambda p:(-p[0],min(p[1])))
            core=parts[0][1]
            centre=np.average([self.xy[u] for u in core],axis=0,weights=[self.size[u] for u in core])
            for count,part,contested in parts[1:]:
                if contested:
                    gap=np.average([hypot(*(self.xy[u]-centre)) for u in part],weights=[self.size[u] for u in part])
                    ranked.append((count*gap*(clocks[o][0]-preferred),o,sorted(part)))
        return sorted(ranked,reverse=True)

    def propose(self, maximum, target, kind, workers, seconds, clocks=None, preferred=0, release=None):
        graph = self.graph
        owners = sorted(set(self.original))
        existing = {}
        for u,indices in self.units.items():
            votes=Counter()
            for i in indices:
                votes[self.original[i]] += int(graph.weights[i])
            existing[u] = votes
        # Each proposed new owner must reach the frontage through actual local contacts.
        # Seed all current components, including a small pocket surrounded by another truck.
        distances = {}
        for o in owners:
            d={u:0 for u in self.units if o in existing[u]}
            queue=deque(sorted(d))
            while queue:
                u=queue.popleft()
                if d[u]>=4:
                    continue
                for v in sorted(self.neighbours[u]):
                    if v not in d:
                        d[v]=d[u]+1
                        queue.append(v)
            distances[o]=d
        centres={o:np.average(graph.xy[[i for i,v in enumerate(self.original) if v==o]],axis=0,
                               weights=graph.weights[[i for i,v in enumerate(self.original) if v==o]]) for o in owners}
        choices={}
        model=cp_model.CpModel()
        selected={}
        cost=[]
        for u in sorted(self.units):
            nearby=sorted((d[u],hypot(*(centres[o]-self.xy[u])),o) for o,d in distances.items() if u in d and o not in existing[u])
            choices[u]=set(existing[u])|{v[2] for v in nearby[:3]}
            for o in sorted(choices[u]):
                if len(choices[u])==1:
                    flag=1
                else:
                    flag=model.new_bool_var(f'u{u}_{o}')
                    model.add_hint(flag,int(o==max(existing[u],key=existing[u].get)))
                selected[u,o]=flag
                moved=self.size[u]-existing[u][o]
                cost.append((round(4*self.size[u]*hypot(*(centres[o]-self.xy[u]))/1000)+moved)*flag)
            if len(choices[u])>1:
                model.add_exactly_one(selected[u,o] for o in sorted(choices[u]))
        for (u,o),flag in selected.items():
            level=distances[o][u]
            if level:
                approach=[selected[v,o] for v in self.neighbours[u] if o in choices[v] and distances[o][v]<level]
                model.add(flag<=sum(approach))
        if release:
            owner,part=release
            for u in part:
                model.add(selected[u,owner]==0)
        for a,b in sorted(self.paired_banks):
            for o in choices[a]|choices[b]:
                model.add(selected.get((a,o),0)==selected.get((b,o),0))
        for (a,b),weight in self.edges.items():
            if choices[a]==choices[b] and len(choices[a])==1:
                continue
            cost.append(2*weight*self._cut(model,a,b,selected,choices))
        shared_runs=[]
        original_owners=defaultdict(set)
        for run,owner in zip(graph.runs,self.original):
            if run:
                original_owners[run].add(owner)
        for run,subunits in self.roads.items():
            if len(subunits)<2:
                continue
            for o in sorted(set.union(*(choices[u] for u in subunits))):
                flags=[selected[u,o] for u in subunits if o in choices[u]]
                present=model.new_bool_var('owns_run')
                model.add_max_equality(present,flags)
                cost.append(400*present)
                shared_runs.append(present)
        model.add(sum(shared_runs)<=sum(len(original_owners[r]) for r,v in self.roads.items() if len(v)>1))
        for o in owners:
            n=model.new_int_var(1,maximum,'address_count')
            model.add(n==sum(self.size[u]*flag for (u,owner),flag in selected.items() if owner==o))
            # Use the same convex daily penalty as dispatch, in intervals small enough
            # to retain its rapidly increasing slope immediately below the hard maximum.
            low=max(1,min(target-250,sum(existing[u][o] for u in self.units)))
            knots=sorted({1,low,maximum,target,*range(low,maximum+1,10)} & set(range(1,maximum+1)))
            penalty=model.new_int_var(0,workload_penalty(0,target,kind)+workload_penalty(maximum,target,kind),'workload')
            for a,b in zip(knots,knots[1:]):
                left,right=(workload_penalty(v,target,kind) for v in (a,b))
                model.add((b-a)*penalty >= (b-a)*left+(right-left)*(n-a))
            cost.append(4*penalty)
            if clocks:
                finish,marginal=clocks[o]
                previous=sum(existing[u][o] for u in self.units)
                # Only a search estimate. The final comparison measures the complete
                # route, queues, both unloads and the actual return to the yard.
                late=model.new_int_var(0,24*3600,'after_preferred')
                model.add(late>=finish-preferred+marginal*(n-previous))
                cost.append(late)
            for region in self.local_components:
                former={o2 for u in region for o2 in existing[u]}
                if len(former)>1:
                    population=[self.size[u]*selected[u,o] for u in region if o in choices[u]]
                    if population:
                        partial=model.new_int_var(0,120,'detached_territory')
                        model.add_min_equality(partial,[120,sum(population)])
                        cost.append(12*partial)
            districts=defaultdict(list)
            for u in self.units:
                if o in choices[u]:
                    for district,q in self.district[u].items():
                        districts[district].append(q*selected[u,o])
            for rows in districts.values():
                small=model.new_int_var(0,70,'partial_community')
                model.add_min_equality(small,[70,sum(rows)])
                cost.append(7*small)
        model.minimize(sum(cost))
        solver=cp_model.CpSolver()
        solver.parameters.num_workers=max(1,min(3,workers))
        solver.parameters.max_time_in_seconds=seconds
        status=solver.solve(model)
        if status not in (cp_model.FEASIBLE,cp_model.OPTIMAL):
            return {},solver.status_name(status)
        labels={u:next(o for o in choices[u] if solver.value(selected[u,o])) for u in self.units}
        return {g['id']:labels[u] for g,u,old in zip(graph.groups,self.unit,self.original) if labels[u]!=old},solver.status_name(status)

    @staticmethod
    def _cut(model,a,b,selected,choices):
        common=choices[a]&choices[b]
        if not common:
            return 1
        cut=model.new_bool_var('open_boundary')
        for o in choices[a]|choices[b]:
            left=selected.get((a,o),0)
            right=selected.get((b,o),0)
            model.add(cut>=left-right)
            model.add(cut>=right-left)
        return cut

