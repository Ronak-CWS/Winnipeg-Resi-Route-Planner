"""Attach small serviced pockets to the area that surrounds them.

This is a planning ownership assumption requested by the operator. It does not
invent a driveway, a railway crossing or a legal truck movement.
"""
from .geography import canonical, shared_boundary


SMALL_POCKET_LIMIT = 10
SURROUNDED_FRACTION = .8


def consolidate(regions, points, geography):
    from .balancing import footprint_separator, linear_separator

    current = {i:dict(r) for i,r in enumerate(regions)}
    changes = []
    while True:
        options = []
        for a,pocket in current.items():
            count = len(pocket['members'])
            geometry = pocket['geometry']
            if not 0 < count < SMALL_POCKET_LIMIT or geometry.geom_type != 'Polygon':
                continue
            perimeter = geometry.length
            if perimeter <= 0:
                continue
            for b,host in current.items():
                if a == b or len(host['members']) <= count or host['geometry'].geom_type != 'Polygon':
                    continue
                shared = shared_boundary(geometry,host['geometry']).length
                fraction = shared / perimeter
                if fraction < SURROUNDED_FRACTION:
                    continue
                union = geometry.union(host['geometry'])
                if union.geom_type != 'Polygon' or not union.is_valid:
                    continue
                if geometry.intersection(host['geometry']).area > .01:
                    continue
                combined = host['members'] | pocket['members']
                service = [points[i] for i in sorted(combined)]
                # The operator's exception concerns tiny railway pockets only.
                # It must never erase water or controlled/high-speed-road banks.
                if linear_separator(union, service, geography, {'waterway','controlled_road','high_speed_road'}):
                    continue
                if footprint_separator(union, service, geography, {'water_area'}):
                    continue
                records = host.get('surrounded_pockets',[]) + pocket.get('surrounded_pockets',[]) + [
                    {'members':sorted(pocket['members']), 'shared_boundary_fraction':fraction}]
                if divider_status(union, combined, {'surrounded_pockets':records}, points, geography, {'railway'})['blocked']:
                    continue
                options.append((-fraction,count,min(pocket['members']),a,b,union,shared))
        if not options:
            break
        negative_fraction,_,_,a,b,union,shared = min(options,key=lambda o:o[:5])
        pocket,host = current.pop(a),current[b]
        record = {'members':sorted(pocket['members']),
                  'surrounding_members_before':sorted(host['members']),
                  'shared_boundary_fraction':round(-negative_fraction,6),
                  'shared_boundary_metres':round(shared,3),
                  'pocket_boundary_metres':round(pocket['geometry'].length,3),
                  'pocket_geometry':canonical(pocket['geometry']),
                  'access_basis':'Surrounded-site planning assumption; truck access remains unverified.'}
        changed = dict(host,geometry=union,members=host['members']|pocket['members'])
        changed['parents'] = host.get('parents',set())|pocket.get('parents',set())
        changed['links'] = host.get('links',[])+pocket.get('links',[])
        changed['boundaries'] = list(dict.fromkeys(host.get('boundaries',[])+pocket.get('boundaries',[])))
        changed['surrounded_pockets'] = host.get('surrounded_pockets',[])+pocket.get('surrounded_pockets',[])+[record]
        current[b] = changed
        changes.append(record)
    return list(current.values()),changes


def assumed_members(region):
    return {i for pocket in region.get('surrounded_pockets',[])
            if 0 < len(pocket['members']) < SMALL_POCKET_LIMIT
            and pocket.get('shared_boundary_fraction',0) >= SURROUNDED_FRACTION
            for i in pocket['members']}


def divider_status(geometry,members,region,points,geography,categories):
    """Exempt fewer than ten recorded railway-pocket addresses, never a community."""
    from .balancing import linear_separator
    full = linear_separator(geometry,[points[i] for i in members],geography,categories)
    if not full:
        return {'blocked':False,'surrounded_pocket_exception':False}
    exceptions = set(members) & assumed_members(region)
    core = set(members)-exceptions
    if set(categories) != {'railway'} or not 0 < len(exceptions) < SMALL_POCKET_LIMIT or len(core) <= len(exceptions):
        return {'blocked':True,'surrounded_pocket_exception':False}
    blocked = linear_separator(geometry,[points[i] for i in core],geography,categories)
    return {'blocked':blocked,'surrounded_pocket_exception':not blocked and bool(core)}
