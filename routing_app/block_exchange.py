"""Whole-block alternatives between adjacent streets for an already selected fleet."""
from collections import defaultdict
from itertools import product

import shapely
from shapely.geometry import Point
from shapely.ops import linemerge, polygonize, unary_union
from shapely.strtree import STRtree

from partition_app.geography import line_parts, project
from .roads import normalized
from .street_ownership import substantial_road


def through_streets(city, roads):
    major = {normalized(edge['name']) for edge in roads if edge.get('name') and substantial_road(edge['tags'])}
    approved = {normalized(edge['name']) for edge in roads if edge.get('name')
                and edge['tags'].get('service') != 'alley'}
    result = []
    for name, segments in sorted(city.items()):
        if name not in approved:
            continue
        network = unary_union(segments)
        if network.geom_type == 'MultiLineString':
            network = linemerge(network)
        for part in line_parts(network):
            line = project(part)
            if line.is_ring or line.length < 500:
                continue
            distance = Point(line.coords[0]).distance(Point(line.coords[-1]))
            # A winding arterial is still a divider. A short bay that returns
            # to its own entrance is an interior service street.
            if name in major or distance >= .7 * line.length:
                result.append((name, part))
    return result


def block_offers(review, owners, streets, barriers):
    """Try either owner for each side of a shared edge, including reciprocal exchanges."""
    if not streets:
        return []
    names, lines = zip(*streets)
    faces = list(polygonize(unary_union(lines)))
    polygons = STRtree(faces)
    road_index = STRtree(lines)
    ids = sorted(review.anchors)
    points = shapely.points([review.anchors[i]['original'] for i in ids])
    drivers = {i:owners[g['id']] for g in review.groups for i in g['members']}
    occupants = defaultdict(lambda: defaultdict(list))
    for j, face in polygons.query(points, predicate='within').T:
        i = ids[j]
        driver = drivers[i]
        kind = review.trucks[driver]['equipment']
        occupants[int(face), kind][driver].append(i)
    mixed = {}
    borders = {}
    for (index, kind), rows in occupants.items():
        if len(rows) != 2:
            continue
        occupied = [review.anchors[i]['original'] for stops in rows.values() for i in stops]
        occupied_hull = project(shapely.multipoints(occupied).convex_hull)
        if len(barriers.query(occupied_hull, predicate='intersects')):
            continue
        if index not in borders:
            face = faces[index]
            # A second arterial carriageway can sit just inside the municipal
            # lot boundary. Test the occupied banks above, not empty road space.
            borders[index] = {names[j] for j in road_index.query(face.boundary)
                              if project(lines[j].intersection(face.boundary)).length > 10}
        if borders[index]:
            mixed[index,kind] = rows
    offers = []
    for (index,kind), a in mixed.items():
        face = faces[index]
        for j in polygons.query(face, predicate='touches'):
            other = int(j)
            b = mixed.get((other,kind))
            if other <= index or b is None or a.keys() != b.keys():
                continue
            shared = face.boundary.intersection(faces[other].boundary)
            if project(shared).length < 15:
                continue
            dividers = sorted(borders[index] | borders[other])
            common = sorted({names[k] for k in road_index.query(shared)
                             if project(lines[k].intersection(shared)).length > 10})
            if not common:
                continue
            pair = sorted(a)
            support = sum(map(len, a.values())) + sum(map(len, b.values()))
            minority = min(map(len, a.values())) + min(map(len, b.values()))
            for first, second in product(pair, repeat=2):
                targets = {i:dest for cell,dest in ((a,first),(b,second))
                           for owner,stops in cell.items() if owner != dest for i in stops}
                offers.append(dict(reason='two adjacent road-bounded blocks', road=', '.join(common),
                                   dividers=dividers, pair=pair, targets=targets, support=support,
                                   minority=minority, blocks=(index,other), assignment=(first,second)))
    return sorted(offers, key=lambda r: (-r['minority'], -r['support'], r['blocks'], r['pair'], r['assignment']))
