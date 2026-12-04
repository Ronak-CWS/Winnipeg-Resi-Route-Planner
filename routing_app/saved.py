"""Resolve a saved plan's exact section library without guessing from filenames."""
from copy import deepcopy
import hashlib
import json


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def restore_work_areas(source, groups, checkpoint, cfg):
    """Restore verified subdivisions for a further fleet search on the same operating inputs."""
    part=checkpoint['partition']
    if (cfg!=checkpoint['settings'] or part['partition_hash']!=source['partition_hash']
            or part.get('key')!=source.get('key') or cfg.get('territory_policy')!='productive_blocks'):
        raise ValueError('Work-area checkpoint uses a different source, policy or operating profile.')
    saved={g['id']:g for g in checkpoint['groups']}
    kinds={f['id']:f['properties']['pickup_type'] for f in part['areas']['features']}
    originals={p['id']:p for p in source['points']}
    proposed={p['id']:p for p in part['points']}
    if (set(proposed)!=set(originals) or len(proposed)!=len(part['points'])
            or len(saved)!=len(checkpoint['groups']) or set(saved)!={g['id'] for g in groups}):
        raise ValueError('Work-area checkpoint does not contain the same addresses and directed passes.')
    identity_fields=('address','lat','lon','pickup_type','access','pickup_street','pickup_road_id','pickup_hold')
    if any(any(proposed[i].get(k)!=originals[i].get(k) for k in identity_fields) for i in originals):
        raise ValueError('Work-area checkpoint changed a source pickup.')
    restored=[]
    for g in groups:
        old=saved[g['id']]
        if (old['members']!=g['members'] or old.get('parent_section')!=g.get('parent_section')
                or old['road_id']!=g['road_id'] or old.get('direction')!=g.get('direction')):
            raise ValueError('Work-area checkpoint changed a directed pass or its original planning section.')
        section=old['section']
        if any(proposed[i]['section']!=section or originals[i]['pickup_type']!=kinds[section] for i in g['members']):
            raise ValueError('Work-area checkpoint splits a pass or changes the required truck type.')
        restored.append({**g,'section':section})
    for change in checkpoint['changes']:
        if change['status']=='SHARED_BY_CLEAN_WORK_AREAS' and (change['boundary']['kind']=='community'
                or not all(change['checks'].get(k) for k in ('whole_road_passes','occupied_parcels_intact','opposite_alley_sides_intact'))):
            raise ValueError('Work-area checkpoint has an unsupported subdivision.')
    return deepcopy(part),restored


def section_library_key(anchor,cfg,sites,budget=None,version='library-4-directed'):
    material=[version,anchor,cfg['search_seconds_per_section'] if budget is None else budget,
              cfg['active_speed_factor'],cfg['general_speed_factor'],cfg['reversal_seconds'],sites]
    if version in ('library-3-diverse','library-4-directed'):
        material += [cfg.get('streams',['garbage','recycling']),cfg.get('section_order_limit',4),
                     cfg.get('connection_refinement_limit',2)]
    return digest(material)


def retain_section_variants(current,previous,expected):
    """Keep new orders and up to two compatible earlier complete orders."""
    result={};expected=sorted(expected)
    for stream in current:
        result[stream]=[];seen=set()
        for variant in [*current.get(stream,[]),*previous.get(stream,[])[:2]]:
            order=tuple(variant['groups'])
            if sorted(order)!=expected or order in seen:continue
            seen.add(order);result[stream].append(variant)
    return result


def saved_library(result,cache):
    anchors_record=json.loads((cache/f"routing-{result['anchor_cache_key']}.anchors.json").read_text('utf-8'))
    groups=deepcopy(anchors_record['groups']);owners={};source_parents={}
    for route in result['routes']:
        for stop in route['stops']:
            ident=stop['AddressId'];owner=stop['WorkArea']
            if ident in owners and owners[ident]!=owner:raise ValueError('Streams disagree about saved work-area ownership.')
            owners[ident]=owner
            if 'Section' in stop:source_parents[ident]=stop['Section']
    parents={f['id']:f['properties'].get('parent_section',f['id']) for f in result['work_areas']['features']}
    for group in groups:
        assigned={owners[i] for i in group['members']}
        if len(assigned)!=1:raise ValueError('A saved work area cuts a complete directed road pass.')
        group['section']=assigned.pop()
        group['parent_section']=source_parents.get(group['members'][0],parents[group['section']])
    cfg=result['settings'];anchor=result['anchor_cache_key']
    owned=digest([anchor,[(g['id'],g['section']) for g in groups]])
    # Equipment-aware plans key the ownership even before the first refinement.
    anchors=[owned] if result.get('selected_iteration',0) else [anchor,owned]
    compatible=[section_library_key(key,cfg,result['sites'],version=v) for key in anchors
                for v in ['library-1','library-2-portfolio','library-3-diverse','library-4-directed']]
    key=result.get('selected_library_key',compatible[0])
    if key not in compatible:raise ValueError('Saved library provenance does not match the selected ownership.')
    library=json.loads((cache/f'routing-{key}.library.json').read_text('utf-8'))
    if set(library['sections'])!=set(parents):raise ValueError('Saved library has different work areas.')
    for section,variants in library['sections'].items():
        expected=sorted(g['id'] for g in groups if g['section']==section)
        if not all(variants.get(stream) and all(sorted(v['groups'])==expected for v in variants[stream])
                for stream in result.get('streams',cfg.get('streams',['garbage','recycling']))):
            raise ValueError('Saved library has different road passes.')
    return library,groups,anchors_record['anchors']
