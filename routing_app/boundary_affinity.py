"""Prefer one driver across weak planning seams, subject to fleet constraints."""
from shapely.geometry import shape
from shapely.ops import unary_union
from partition_app.geography import polygon_parts, project,shared_boundary
from functools import lru_cache
from itertools import combinations


def footprint(geometry):
    """Drop collapsed cadastral edges after projection of a multipart service area."""
    value=project(shape(geometry))
    if value.geom_type=='GeometryCollection':
        parts=polygon_parts(value)
        if parts:return unary_union(parts)
    return value


def weights(partition,adjacency,parents):
    evidence={tuple(sorted(item['sections'])):item for item in partition.get('boundary_affinities',[])}
    if not evidence:return []
    polygons={f['id']:footprint(f['geometry']) for f in partition['areas']['features']}
    result=[]
    for a,neighbours in sorted(adjacency.items()):
        for b in sorted(neighbours):
            if b<=a or parents.get(a,a)==parents.get(b,b):continue
            item=evidence.get(tuple(sorted((parents.get(a,a),parents.get(b,b)))))
            if not item:continue
            shared=shared_boundary(polygons[a],polygons[b]).length
            if shared<20:continue
            # Long ordinary-street seams create stronger reunion preference;
            # protected major dividers do not earn this preference.
            value=round(shared*(1-item['strength'])**2/10)
            if value:result.append((a,b,value))
    return result


def separation_cost(members,edges):
    selected=set(members)
    return sum(weight for a,b,weight in edges if (a in selected)!=(b in selected))


class TerritoryContact:
    """Compare physical shared edges of road-accessible, equipment-compatible neighbours."""

    def __init__(self, links, parents, evidence=(), subdivisions=()):
        self.edges = {area: {} for area in parents}
        profiles = {frozenset(row['sections']): row for row in evidence}
        # A work area may itself have been subdivided in a later round.
        ancestry = {}
        barriers = set()
        for split in subdivisions:
            for child in split.get('children', ()):
                ancestry[child] = split['parent']
            if split.get('boundary', {}).get('kind') in {'railway','waterway','controlled_road','high_speed_road'}:
                barriers.add(split['parent'])
        banks = {}
        for area in parents:
            child = area
            banks[area] = {}
            while child in ancestry:
                parent = ancestry[child]
                if parent in barriers:
                    banks[area][parent] = child
                child = parent
        for link in links:
            a, b = link['a'], link['b']
            length = link['shared_boundary_m']
            if length <= 0 or a not in parents or b not in parents:
                continue
            if any(banks[b].get(key, bank) != bank for key, bank in banks[a].items()):
                continue
            profile = profiles.get(frozenset((parents[a], parents[b])))
            if profile and profile.get('shared_m', 0) > 0:
                length *= max(0.0, 1 - profile.get('major_m', 0) / profile['shared_m'])
            self.edges[a][b] = length
            self.edges[b][a] = length
        self.pockets = lru_cache(maxsize=16384)(self._pockets)

    def _pockets(self, members):
        if len(members) < 2:
            return ()
        pockets = []
        for area in sorted(members):
            edges = self.edges.get(area, {})
            inside = sum(length for other, length in edges.items() if other in members)
            # Require a substantial edge to a single alternative neighbour.
            # Several unrelated owners surrounding a well-attached piece do
            # not together constitute a better owner.
            outside = max((length for other, length in edges.items() if other not in members), default=0)
            if outside >= 100 and outside > 4 * inside:
                pockets.append(area)
        return tuple(pockets)

    def exchanges(self, chosen, graph, counts, capacities, limit=80):
        from .optimizer import territory_connected
        proposals = {}
        for first, second in combinations(chosen, 2):
            kind = first.get('pickup_type')
            if kind not in capacities or second.get('pickup_type') != kind:
                continue
            left, right = (frozenset(c['sections']) for c in (first, second))
            pockets = set(self.pockets(left) + self.pockets(right))
            if not pockets:
                continue
            for a in left | {None}:
                for b in right | {None}:
                    if a not in pockets and b not in pockets:
                        continue
                    if not ((a in pockets and self.edges[a].keys() & right) or
                            (b in pockets and self.edges[b].keys() & left)):
                        continue
                    x = (left - {a}) | ({b} if b else set())
                    y = (right - {b}) | ({a} if a else set())
                    if not x or not y or max(len(x),len(y)) > 10:
                        continue
                    nx, ny = (sum(counts[s] for s in group) for group in (x,y))
                    if max(nx, ny) > capacities[kind]:
                        continue
                    gain = len(pockets) - len(self.pockets(x)) - len(self.pockets(y))
                    if gain > 0 and territory_connected(x, graph) and territory_connected(y, graph):
                        key = tuple(sorted((tuple(sorted(x)), tuple(sorted(y)))))
                        proposals[key] = (-gain, abs(nx-ny), key)
        best = sorted(proposals.values())[:limit//2]
        return {frozenset(part) for _, _, pair in best for part in pair}
