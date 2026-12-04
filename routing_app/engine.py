"""Reusable full-section routes, independent stream fleets and exact road replay."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from time import perf_counter

import numpy as np
from shapely.geometry import shape

from partition_app.geography import project
from . import VERSION
from .settings import settings as validate_settings, clock_seconds, clock_label,stream_settings,load_limits,require_routable
from .roads import inventory, make_groups, angle
from .osrm import OSRM, coordinate
from .optimizer import EXACT_SECTION_PASSES, PRODUCTIVE_OBJECTIVES, connected_sets, section_orders, fleet_costs, fleet_cover,cohesive_candidates,reunion_exchanges,consolidation_candidates,pocket_affinity_regret
from .load_sites import expand_passes, expand_library, endpoint_key
from .work_areas import subdivide_overlong
from .parallel import workers, bounded_map, section_portfolio_job, shortlist_territory, worker_count
from .saved import section_library_key
from .sections import problem_matrix, measured_variant, select_variants
from .equipment import RATE, TYPES, daily_capacity, equipment_partition, for_equipment, section_types
from .territory import CollectionGeography, NoMeasuredDay, assign_frontages, avoid_subdivisions, collection_span_km, protect_blocks, residential_blocks, whole_sections
from .street_ownership import street_runs
from .boundary_affinity import footprint


def dump(path, value):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    temporary.replace(path)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def allocation_fingerprint():
    modules=('engine','equipment','optimizer','parallel','sections','connections','saved',
             'facilities','facility_search','load_sites','settings','osrm','boundary_affinity','territory','street_ownership','frontage_refinement','neighbour_exchange','curb_cleanup','block_exchange','work_areas','workload')
    return digest([hashlib.sha256(Path(__file__).with_name(name+'.py').read_bytes()).hexdigest()
                   for name in modules])


def prepare(partition, cfg, cache, progress):
    roads=inventory(cache,progress)
    anchor_key=digest([partition['partition_hash'],roads['source_hash'],
        hashlib.sha256(Path(__file__).with_name('roads.py').read_bytes()).hexdigest()])
    anchor_path=cache/f'routing-{anchor_key}.anchors.json'
    if anchor_path.exists():
        saved=json.loads(anchor_path.read_text(encoding='utf-8'))
        groups,anchors,reviews=saved['groups'],saved['anchors'],saved['reviews']
    else:
        progress(5,'Inferring right-side road passes from the local street network')
        groups,anchors,reviews=make_groups(partition,roads)
        dump(anchor_path,{'groups':groups,'anchors':anchors,'reviews':reviews})
    if protect_blocks(cfg):
        blocks=residential_blocks(groups,roads.get('roads',()))
        runs=street_runs(roads.get('roads',())) if cfg.get('territory_policy')=='productive_blocks' else {}
        for g in groups:
            if g.get('road_id') in blocks:
                g['frontage_block']=blocks[g['road_id']]
            if g.get('road_id') in runs:
                g['street_run']=runs[g['road_id']]
    road=OSRM(cache,'directed-v1:'+roads['source_hash'],progress,cfg['table_locations'])
    sites={'yard':road.facility(cfg['yard']), **{s:road.facility(cfg[s]['receiver']) for s in cfg.get('streams',['garbage','recycling'])}}
    core={}
    for i,g in enumerate(groups):
        progress(6+15*i/max(1,len(groups)),f"Road pass {i+1:,}/{len(groups):,}: {g['road_name']}")
        result=road.route([anchors[x] for x in g['members']])
        core[g['id']]=result
        # Geometry and costs use the same anchors; original property points are
        # never substituted into a replay of cached road-side coordinates.
        unique=[]
        for ident in g['members']:
            a=anchors[ident]
            if not unique or a['coordinate']!=unique[-1]['coordinate'] or a['bearing']!=unique[-1]['bearing']:
                unique.append(a)
        for j,leg in enumerate(result['legs']):
            if leg['meters']>2 and (angle(unique[j]['bearing'],leg['departure_bearing'])>65 or
                                   angle(unique[j+1]['bearing'],leg['arrival_bearing'])>65):
                reviews.append({'id':unique[j]['id'],'section':g['section'],'issues':['road_direction_replay_mismatch']})
    # A replay diagnostic must also travel with the individual pickup export
    # and popup. A global warning alone must not leave that point labelled as
    # supported right-curb service. This does not change geometry or route cost.
    for review in reviews:
        anchor=anchors[review['id']]
        anchor['review']=list(dict.fromkeys([*anchor['review'],*review['issues']]))
    return road,groups,anchors,reviews,core,sites,anchor_key


def measured_seconds(path,cfg,active=True):
    return path['seconds']/cfg['active_speed_factor' if active else 'general_speed_factor']+path['reversals']*cfg['reversal_seconds']


def build_library(partition,cfg,cache,road,groups,core,sites,anchor_key,progress,previous=None):
    with workers(cfg.get('local_solver_workers',1)) as pool:
        return _build_library(partition,cfg,cache,road,groups,core,sites,anchor_key,progress,previous,pool)


def _build_library(partition,cfg,cache,road,groups,core,sites,anchor_key,progress,previous,pool):
    key=section_library_key(anchor_key,cfg,sites)
    path=cache/f'routing-{key}.library.json'
    if path.exists():
        progress(52,'Reusing complete section orders and their measured road costs')
        saved=json.loads(path.read_text(encoding='utf-8'))
        saved['performance']={'cache_hit':True,'search_jobs':0}
        return saved
    # A longer time-limited solve need not beat every shorter solve. Keep a
    # bounded portfolio from an exact compatible lower-budget library, never
    # an arbitrary cache file or a library with different road ownership.
    earlier=None
    for budget in range(cfg['search_seconds_per_section'],0,-1):
        for version in ['library-4-directed','library-3-diverse','library-2-portfolio','library-1']:
            prior_key=section_library_key(anchor_key,cfg,sites,budget,version)
            prior_path=cache/f'routing-{prior_key}.library.json'
            if prior_path.exists():
                candidate=json.loads(prior_path.read_text(encoding='utf-8'))
                if candidate.get('key')==prior_key:earlier=candidate;break
        if earlier:break
    by_section=defaultdict(list)
    for g in groups:by_section[g['section']].append(g)
    # Three-to-many / many-to-two gateway tables, never citywide all-pairs.
    progress(22,'Calculating depot and receiver travel for every road pass')
    selected=cfg.get('streams',['garbage','recycling'])
    enter,_=road.table([sites['yard'],*[sites[s] for s in selected]],[g['start'] for g in groups])
    leave,_=road.table([g['end'] for g in groups],[sites[s] for s in selected])
    result={'sections':{},'dispatch':{},'from_rf':{},'to_rf':{},'return':{},'key':key}
    checkpoint_path=cache/f'routing-{key}.library-progress.json'
    if checkpoint_path.exists():
        saved=json.loads(checkpoint_path.read_text(encoding='utf-8'))
        if saved.get('key')==key:result['sections']=saved.get('sections',{})
    indices={g['id']:i for i,g in enumerate(groups)}
    result['dispatch']={g['id']:float(enter[0,i]) for i,g in enumerate(groups)}
    for s,stream in enumerate(selected):
        result['from_rf'][stream]={g['id']:float(enter[s+1,i]) for i,g in enumerate(groups)}
        result['to_rf'][stream]={g['id']:float(leave[i,s]) for i,g in enumerate(groups)}
        result['return'][stream]=road.route([sites[stream],sites['yard']])['seconds']
    if not all(math.isfinite(v) for x in [result['dispatch'],*result['from_rf'].values(),*result['to_rf'].values()] for v in x.values()):
        raise ValueError('Some road passes cannot reach their depot/receiver. Check the access diagnostics; no straight-line travel was substituted.')
    limit=cfg.get('section_order_limit',4); seconds=max(1,cfg['search_seconds_per_section']//2)
    contexts={}; queue={}; performance={'cache_hit':False,'search_jobs':0,'exact_short_jobs':0,'deduplicated_jobs':0,
        'discovered_orders':0,'retained_orders':0,'worker_task_seconds':0.,'result_processing_seconds':0.,
        'limit_seconds_per_alternative':seconds,'queue':queue}
    def complete(section):
        variants=result['sections'].get(section)
        expected=sorted(g['id'] for g in by_section[section])
        return variants and all(variants.get(s) and all(sorted(v['groups'])==expected for v in variants[s]) for s in selected)
    def tasks():
        for k,(section,units) in enumerate(sorted(by_section.items())):
            if complete(section):
                progress(24+27*k/len(by_section),f'Reusing completed section {k+1}/{len(by_section)}')
                continue
            if previous and section in previous['sections']:
                result['sections'][section]=previous['sections'][section]
                if complete(section):
                    continue
            progress(24+27*k/len(by_section),f"Sequencing complete section {k+1}/{len(by_section)} ({len(units)} directed road passes)")
            matrix=problem_matrix(cache,units,road)
            jobs={}
            for s,stream in enumerate(selected):
                for origin in [0,s+1]:
                    inc=[float(enter[origin,indices[g['id']]]) for g in units]
                    out=[float(leave[indices[g['id']],s]) for g in units]
                    signature=(tuple(inc),tuple(out),seconds)
                    if signature in jobs:
                        performance['deduplicated_jobs']+=1
                    else:
                        jobs[signature]=(matrix,inc,out,seconds)
            contexts[section]={'units':units,'matrix':matrix,'waiting':len(jobs),'orders':{}}
            for number,arguments in enumerate(jobs.values()):
                performance['search_jobs']+=1
                if len(units)<=EXACT_SECTION_PASSES:performance['exact_short_jobs']+=1
                yield (section,number),arguments,limit
    def checkpoint():
        progress(None,f"Sequencing ready section alternatives with {worker_count(cfg.get('local_solver_workers',1))} local workers")
    for (section,number),orders,wall in bounded_map(pool,section_portfolio_job,tasks(),checkpoint,ordered=False,metrics=queue):
        context=contexts[section];context['orders'][number]=orders
        performance['worker_task_seconds']+=wall
        context['waiting']-=1
        if context['waiting']:
            continue
        begin=perf_counter();units=context['units']; matrix=context['matrix']
        unique={tuple(o) for number in sorted(context['orders']) for o in context['orders'][number]}
        performance['discovered_orders']+=len(unique)
        expected=[g['id'] for g in units]
        proposals=[]; orders_by_ids={}
        for order in sorted(unique):
            if sorted(order)!=list(range(len(units))):
                raise ValueError('A section search lost or repeated a directed pass.')
            ids=[units[i]['id'] for i in order];orders_by_ids[tuple(ids)]=order
            proposals.append({'groups':ids,'joins':[],
                'internal_seconds':sum(measured_seconds(core[g],cfg) for g in ids)+
                    sum(matrix[a,b]/cfg['active_speed_factor'] for a,b in zip(order,order[1:])),
                'start':units[order[0]]['start'],'end':units[order[-1]]['end']})
        measured={};connectors={}; library={}
        for stream in selected:
            old=earlier['sections'].get(section,{}).get(stream,[]) if earlier else []
            def score(v):
                return (v['internal_seconds']+(result['dispatch'][v['groups'][0]]+
                    result['to_rf'][stream][v['groups'][-1]])/cfg['general_speed_factor'])
            shortlisted=select_variants(proposals,expected,limit,score,old)
            actual=[]
            for variant in shortlisted:
                ident=tuple(variant['groups'])
                if ident not in measured:
                    measured[ident]=(measured_variant(orders_by_ids[ident],units,core,cfg,road,connectors)
                                     if ident in orders_by_ids else variant)
                actual.append(measured[ident])
            # Orders may share measured costs, but stream records must be
            # independent when the pickup-site expansion updates them.
            library[stream]=[dict(v) for v in select_variants(actual,expected,limit,score,old)]
        result['sections'][section]=library
        performance['retained_orders']+=len({tuple(v['groups']) for rows in library.values() for v in rows})
        performance['result_processing_seconds']+=perf_counter()-begin
        dump(checkpoint_path,result)
        progress(None,f'Completed section {section}; saved complete alternatives')
        del contexts[section]
    result['performance']=performance
    dump(path,result)
    return result


def adjacency(partition, library, road, progress):
    kinds=section_types(partition)
    if len(set(kinds.values()))>1 and all(t in TYPES for t in kinds.values()):
        graph={};links=[]
        for kind in TYPES:
            features=[f for f in partition['areas']['features'] if kinds[f['id']]==kind]
            own,edges=adjacency({'areas':{'features':features}},library,road,progress)
            graph.update(own);links.extend(edges)
        return graph,links
    polygons={f['id']:footprint(f['geometry']) for f in partition['areas']['features']}
    ids=sorted(polygons);links=[];graph={s:set() for s in ids}
    for i,a in enumerate(ids):
        for b in ids[i+1:]:
            distance=polygons[a].distance(polygons[b])
            shared=polygons[a].boundary.intersection(polygons[b].boundary).length
            if shared<5 and distance>80:continue
            va=next(iter(library['sections'][a].values()));vb=next(iter(library['sections'][b].values()))
            # An actual road path corroborates a geographic neighbour. Endpoint
            # routes may be longer than the shared edge; retain their distances.
            options=[road.route([x['end'],y['start']]) for x in va[:1] for y in vb[:1]]
            if not options:continue
            graph[a].add(b);graph[b].add(a)
            links.append({'a':a,'b':b,'gap_m':round(distance,2),'shared_boundary_m':round(shared,2),
                          'road_connection_m':round(options[0]['meters'],1),'kind':'geographic_adjacency'})
    # A service-free gap does not demand a dedicated truck. Connect each
    # disconnected component to its nearest operational neighbours via actual
    # roads. These remain explicit gap links, never invented shared boundaries.
    components=[];seen=set()
    for start in ids:
        if start in seen:continue
        component={start};todo=[start]
        while todo:
            for nxt in graph[todo.pop()]-component:component.add(nxt);todo.append(nxt)
        components.append(component);seen.update(component)
    main=max(components,key=len)
    for component in components:
        if component==main:continue
        pairs=sorted((polygons[a].distance(polygons[b]),a,b) for a in component for b in main)
        nearest=pairs[0][0]
        eligible=[p for p in pairs if p[0]<=nearest*1.35+300][:3]
        for distance,a,b in eligible:
            progress(None,f'Checking road access from isolated service area {a} to nearby {b}')
            x=next(iter(library['sections'][a].values()))[0];y=next(iter(library['sections'][b].values()))[0]
            forward=road.route([x['end'],y['start']]);reverse=road.route([y['end'],x['start']])
            graph[a].add(b);graph[b].add(a)
            links.append({'a':a,'b':b,'kind':'road_gap_connection','gap_m':round(distance,2),
                'shared_boundary_m':0,'nearest_component_gap_m':round(nearest,2),
                'road_connection_m':round(min(forward['meters'],reverse['meters']),1),
                'reason':'Isolated service component connected to its nearest road-accessible neighbours; polygons preserved'})
    return graph,links


def choose_variants(order,variants,connections,cfg,stream,library):
    # Entry/exit DP over entire section variants; no interleaved section visits.
    states=[]
    for i,section in enumerate(order):
        row=[]
        for v,variant in enumerate(variants[section]):
            work=variant['internal_seconds']
            if i==0:
                row.append((work+library['dispatch'][variant['groups'][0]]/cfg['general_speed_factor'],[v]))
            else:
                row.append(min((previous[0]+connections[(order[i-1],u,section,v)]+work,previous[1]+[v])
                               for u,previous in enumerate(states[-1])))
        states.append(row)
    return [p[1] for p in sorted(states[-1],key=lambda p:p[0])]


def territory_priority(candidate):
    return (candidate['plan']['late_seconds'],candidate['plan']['paid_seconds']/max(1,len(candidate['sequence'])),
            tuple(sorted(candidate['sections'])))


def allocate(partition,cfg,stream,groups,core,library,road,graph,progress,macro=None,seeds=(),return_candidates=False,prior_territories=None):
    with workers(cfg.get('local_solver_workers',1)) as pool:
        return _allocate(partition,cfg,stream,groups,core,library,road,graph,progress,macro,seeds,pool,return_candidates,prior_territories)


def _allocate(partition,cfg,stream,groups,core,library,road,graph,progress,macro,seeds,pool,return_candidates=False,prior_territories=None):
    cfg=stream_settings(cfg,stream)
    fleet_measurements=[];evaluation_metrics={'screening':{},'load_refinement':{},'connection_refinement':{}}
    def cover(candidates,**kwargs):
        progress(None,f"{stream.title()}: choosing the complete fleet with {worker_count(cfg.get('fleet_solver_workers',1))} search workers")
        return fleet_cover(ids,candidates,cfg['fleet_search_seconds'],search_workers=cfg.get('fleet_solver_workers',1),
                           metrics=fleet_measurements,community_first=whole_sections(cfg),
                           productive=cfg.get('territory_policy')=='productive_blocks',**kwargs)
    normal_capacity,hard_capacity=load_limits(cfg,stream)
    unit={g['id']:g for g in groups};ids=sorted(library['sections'])
    variants={s:library['sections'][s][stream] for s in ids}
    # Small gateway matrix only, not all service addresses. Actual connector
    # geometry and reversal costs are loaded lazily for shortlisted orders.
    gateways=[(s,i,v) for s in ids for i,v in enumerate(variants[s])]
    matrix,_=road.table([v['end'] for _,_,v in gateways],[v['start'] for _,_,v in gateways])
    costs={}
    for i,(a,_,_) in enumerate(gateways):
        for j,(b,_,_) in enumerate(gateways):
            if a!=b:costs[a,b]=min(costs.get((a,b),math.inf),matrix[i,j]/cfg['active_speed_factor'])
    class Connectors(dict):
        def __missing__(self,key):
            a,i,b,j=key
            self[key]=measured_seconds(road.route([variants[a][i]['end'],variants[b][j]['start']]),cfg)
            return self[key]
    joins=Connectors()
    counts=Counter()
    for g in groups:counts[g['section']]+=g['count']
    fixed=60*sum(cfg[k] for k in ['pretrip_minutes','break_minutes','fueling_minutes','unpaid_lunch_minutes'])
    hard=clock_seconds(cfg['latest_return'])-clock_seconds(cfg['crew_start'])
    geography=None
    if protect_blocks(cfg):
        # This upper bound is for screening only. The load solver enforces actual
        # receiver closing on each unload; the yard window is a preference.
        hard=clock_seconds(cfg[stream]['receiver']['closes'])-clock_seconds(cfg['crew_start'])+library['return'][stream]/cfg['general_speed_factor']
        if partition.get('points'):
            geography=CollectionGeography(partition['points'],set(ids))
    minimum_seconds_per_pickup=max(cfg['pickup_seconds'],60/cfg['active_collection_pickups_per_minute']) if cfg['use_observed_collection_pace'] else cfg['pickup_seconds']
    rate=RATE if cfg.get('operating_equipment') else 1.
    dwell=cfg['pickup_seconds']*rate
    minimum_seconds_per_pickup-=cfg['pickup_seconds']*(1-rate)
    max_count=math.floor((hard-fixed)/minimum_seconds_per_pickup)
    if cfg.get('operating_equipment'):
        max_count=min(max_count, cfg['daily_capacity'][cfg['operating_equipment']]['maximum'],
                      math.floor(cfg['planned_loads']*hard_capacity/rate))
    work={s:min(v['internal_seconds'] for v in variants[s])+counts[s]*dwell for s in ids}
    def estimate(members):
        quantity=sum(counts[s] for s in members)
        dispatch=min(library['dispatch'][v['groups'][0]] for s in members for v in variants[s])
        receiver=min(library['to_rf'][stream][v['groups'][-1]] for s in members for v in variants[s])
        collection=sum(work[s] for s in members)
        if cfg['use_observed_collection_pace']:
            collection=max(collection,quantity*minimum_seconds_per_pickup)
        return (fixed+collection+(dispatch+receiver+library['return'][stream])/cfg['general_speed_factor']+
            (cfg['planned_loads'] if cfg.get('operating_equipment') else math.ceil(quantity/hard_capacity))*cfg[stream]['receiver']['onsite_minutes']*60)
    def rank_estimate(members):
        quantity=sum(counts[s] for s in members)
        intermediate=max(0,math.ceil(quantity/hard_capacity)-1)
        haul=min(library['to_rf'][stream][v['groups'][-1]]+
                 library['from_rf'][stream][v['groups'][0]] for s in members for v in variants[s])
        # Rank crowded beams with real receiver travel, but do not turn this
        # approximation into a new feasibility veto. Full load DP/replay still
        # charges the actual dump locations, road paths and elapsed time.
        return estimate(members)+intermediate*haul/cfg['general_speed_factor']
    parents={f['id']:f['properties'].get('parent_section',f['id']) for f in partition['areas']['features']}
    from .boundary_affinity import weights,separation_cost
    seam_affinities=weights(partition,graph,parents)
    cohesive=cohesive_candidates(ids,graph,parents,counts,max_count)
    if prior_territories is None:
        territories=connected_sets(ids,graph,counts,max_count,estimate=estimate,time_limit=hard,
            seeds=[*seeds,*cohesive],rank_estimate=rank_estimate,
            locality_rank=(lambda g:tuple(geography.measure(g).values())) if geography else None)
    else:
        # The facility coordinator still holds every complete first-round
        # candidate. A new exchange adds only its proposed memberships.
        territories=[frozenset(members) for members in seeds]
    internal={g['id']:measured_seconds(core[g['id']],cfg) for g in groups}
    candidates=[];tested=0;refined=0
    if macro:
        macro_groups,macro_core,macro_library=macro
        screen_unit={g['id']:g for g in macro_groups}
        screen_internal={g['id']:measured_seconds(macro_core[g['id']],cfg) for g in macro_groups}
        screen_variants={s:macro_library['sections'][s][stream] for s in ids}
    else:screen_unit,screen_internal,screen_variants,macro_library=unit,internal,variants,library
    def prepare_evaluation(order,selected,shared,fine=False):
        if cfg.get('operating_equipment'):
            # A two-load day can require a dump inside a road pass even when
            # that pass itself fits. Evaluate every permitted physical break.
            fine=True
        selected_unit,selected_internal,selected_variants,selected_library=(unit,internal,variants,library) if fine else (screen_unit,screen_internal,screen_variants,macro_library)
        group_ids=[];connectors=[]
        for t,(s,v) in enumerate(zip(order,selected)):
            variant=selected_variants[s][v]
            if t:connectors.append(joins[order[t-1],selected[t-1],s,v])
            group_ids.extend(variant['groups']);connectors.extend(variant['joins'])
        if not fine and any(selected_unit[g]['count']>hard_capacity for g in group_ids):
            return prepare_evaluation(order,selected,shared,True)
        # Every alternative in this territory contains the same groups. Pickle
        # each site's immutable costs and counts once per task, across all orders.
        if fine not in shared:
            shared[fine]=({g:{'id':g,'count':selected_unit[g]['count']} for g in group_ids},
                          {g:selected_internal[g] for g in group_ids},
                          {g:selected_library['dispatch'][g] for g in group_ids},
                          {g:selected_library['to_rf'][stream][g] for g in group_ids},
                          {g:selected_library['from_rf'][stream][g] for g in group_ids})
        sites,inside,dispatch,to_rf,from_rf=shared[fine]
        metadata={'sections':order,'variants':selected,'sequence':group_ids,
                  'pocket_affinity_regret':pocket_affinity_regret(order,graph,counts,costs),
                  'weak_boundary_separation_cost':separation_cost(order,seam_affinities)}
        if geography:
            metadata.update(geography.measure(order))
        arguments=([sites[g] for g in group_ids],inside,connectors,dispatch,to_rf,from_rf,
            selected_library['return'][stream],cfg,stream)
        return metadata,arguments
    options={}
    last_message=[f'{stream.title()}: evaluating connected territories']
    def checkpoint():progress(None,last_message[0])
    def screen_tasks(requested):
        nonlocal tested
        for k,members in enumerate(requested):
            last_message[0]=f"{stream.title()}: evaluating adjacent section groups {k+1}/{len(requested)} with {worker_count(cfg.get('local_solver_workers',1))} local workers"
            checkpoint()
            minimum=sum(min(v['internal_seconds'] for v in variants[s])+counts[s]*dwell for s in members)
            if cfg['use_observed_collection_pace']:
                minimum=max(minimum,sum(counts[s] for s in members)*minimum_seconds_per_pickup)
            minimum+=fixed
            if len(members)>1 and minimum>hard:continue
            orders=section_orders(members,graph,costs)
            # Rank complete orders; never impose a named-road direction or a
            # receiver trip at every section seam.
            orders.sort(key=lambda order:min(library['dispatch'][v['groups'][0]] for v in variants[order[0]])/cfg['general_speed_factor']+
                sum(costs[a,b] for a,b in zip(order,order[1:]))+
                min(library['to_rf'][stream][v['groups'][-1]] for v in variants[order[-1]])/cfg['general_speed_factor'])
            alternatives=[];shared={}
            for order in orders[:6]:
                for selected in choose_variants(order,variants,joins,cfg,stream,library):
                    alternatives.append(prepare_evaluation(order,selected,shared));tested+=1
            yield k,alternatives
    def evaluate(requested):
        completed={}
        for token,best,choices in bounded_map(pool,shortlist_territory,screen_tasks(requested),checkpoint,
                                      ordered=False,metrics=evaluation_metrics['screening']):
            if best:completed[token]=(best,choices)
        # Completion order must not change candidate IDs or tie-breaking.
        for token,(best,choices) in sorted(completed.items()):
            options[len(candidates)]=choices
            candidates.append(best)
    evaluate(territories)
    from .connections import improve_connections
    affected=improve_connections(candidates,stream,cfg,library,groups,core,macro,road,pool,progress,
                                 evaluation_metrics['connection_refinement'],connector_seconds=joins)
    if affected:
        # Keep old candidates intact. Add fully costed replacements for a
        # bounded promising set, then let the same whole-fleet cover choose.
        nearby={area:rank for area,rank in (prior_territories or {}).items() if area & affected}
        for candidate in candidates:
            area=frozenset(candidate['sections'])
            if area & affected:
                rank=territory_priority(candidate)
                if area not in nearby or rank<nearby[area]:nearby[area]=rank
        requested=sorted(nearby,key=lambda area:nearby[area])[:16]
        evaluate(requested)
    # Whole-pass plans screen the fleet candidates cheaply. Real dump decisions
    # are ALWAYS refined at physical pickup sites before a route is delivered.
    # Also refine near-window alternatives so coarse dump positions cannot hide
    # a useful multi-section truck day.
    done=set(range(len(candidates))) if cfg.get('operating_equipment') else set()
    if done:refined=len(done)
    def refine(indices):
        nonlocal refined
        pending=sorted(set(indices)-done)
        def tasks():
            for n,i in enumerate(pending):
                last_message[0]=f'{stream.title()}: optimizing real load breaks {n+1}/{len(pending)} with {worker_count(cfg.get("local_solver_workers",1))} local workers'
                shared={}
                yield i,[prepare_evaluation(order,selected,shared,True) for order,selected in options[i]]
        for i,best,_ in bounded_map(pool,shortlist_territory,tasks(),checkpoint,
                                    ordered=False,metrics=evaluation_metrics['load_refinement']):
            if best:candidates[i]=best
            else:raise ValueError('A screened territory has no physical-site load plan.')
            done.add(i);refined+=1
    if macro:
        promising=set()
        for section in ids:
            eligible=[i for i,c in enumerate(candidates) if section in c['sections']]
            eligible.sort(key=lambda i:(candidates[i]['plan']['late_seconds']+candidates[i]['plan']['early_seconds'],
                candidates[i]['plan']['paid_seconds']/sum(counts[s] for s in candidates[i]['sections'])))
            promising.update(eligible[:14])
        refine(promising)
    if return_candidates:
        # Facility alternatives contribute exact complete territories to ONE
        # stream-wide cover. A single depot/receiver need not cover the city.
        if macro:
            requested={frozenset(v) for v in [*seeds,*cohesive]}
            refine(i for i,c in enumerate(candidates) if len(c['sections'])==1 or frozenset(c['sections']) in requested)
        exact=[c for i,c in enumerate(candidates) if not macro or i in done]
        return exact,{'evaluated_orders':tested,'physical_site_territories':refined,
            'candidate_territories':len(territories),'whole_parent_candidate_count':len(cohesive),
            'evaluation_queues':evaluation_metrics,'fleet_solve_phases':fleet_measurements}
    while True:
        chosen,status=cover(candidates,parent_sections=parents)
        pending=[i for i,c in enumerate(candidates) if any(c is selected for selected in chosen) and i not in done]
        if not macro or not pending:break
        refine(pending)
    fewer,status_fewer=cover(candidates,overtime_first=True,parent_sections=parents)
    if macro:
        refine([i for i,c in enumerate(candidates) if any(c is selected for selected in fewer)])
        # Refinement can change costs. Report comparisons from the same exact
        # physical-site candidate pool, excluding all unrefined screens.
        exact=[c for i,c in enumerate(candidates) if i in done]
        chosen,status=cover(exact,parent_sections=parents)
        fewer,status_fewer=cover(exact,overtime_first=True,parent_sections=parents)
    exchange_count=0;exchange_rounds=0;consolidation_count=0
    for _ in range(3):
        consolidation=consolidation_candidates(chosen,graph,parents,counts,max_count,estimate,hard,
            rank_estimate=rank_estimate)
        proposed=reunion_exchanges(chosen,graph,parents,counts,max_count)|consolidation
        known={frozenset(c['sections']) for c in candidates}
        new=sorted(proposed-known,key=lambda s:tuple(sorted(s)))
        if new:evaluate(new)
        indices={i for i,c in enumerate(candidates) if frozenset(c['sections']) in proposed}
        pending=indices-done if macro else set()
        if not new and not pending:break
        exchange_rounds+=1
        exchange_count+=len(new)
        consolidation_count+=len(set(new)&consolidation)
        if macro:refine(pending)
        exact=[c for i,c in enumerate(candidates) if not macro or i in done]
        progress(None,f'{stream.title()}: testing truck removal, nearby transfers and whole-section exchanges')
        chosen,status=cover(exact,parent_sections=parents)
    if exchange_rounds:
        exact=[c for i,c in enumerate(candidates) if not macro or i in done]
        fewer,status_fewer=cover(exact,overtime_first=True,parent_sections=parents)
    window_met=all(c['plan']['late_seconds']==0 and c['plan']['early_seconds']==0 for c in chosen)
    return chosen,{'candidate_territories':len(territories),'evaluated_orders':tested,'feasible_candidates':len(candidates),
        'physical_site_territories':refined,'local_solver_workers':worker_count(cfg.get('local_solver_workers',1)),
        'fleet_solver_workers':worker_count(cfg.get('fleet_solver_workers',1)),
        'evaluation_queues':evaluation_metrics,'fleet_solve_phases':fleet_measurements,
        'search_method':'Whole-parent and connected territories, physical-site loads, truck-removal/transfer and reunion proposals, fleet-wide cover',
        'whole_parent_candidate_count':len(cohesive),'additional_reunion_territories':exchange_count,'reunion_rounds':exchange_rounds,
        'additional_consolidation_territories':consolidation_count,
        'connected_beam_per_depth':1200,'beam_ranking':'Estimated day including intermediate receiver round trips; ranking only, not a feasibility constraint',
        'solver_stages':status,'scope':'Best tested connected work-area variants; not a proof of global fleet minimum',
        'objective_order':(list(PRODUCTIVE_OBJECTIVES) if cfg.get('territory_policy')=='productive_blocks' else
                           ['whole_sections','community_owners','collection_gaps','trucks','collection_spread','latest_return','dump_fill','paid_time','earliest_return']
                           if whole_sections(cfg) else (['return_window'] if window_met else ['latest_return'])+['trucks','dump_fill_shortfall','small_pocket_road_regret','planning_section_fragmentation','weak_boundary_separation','total_paid_time']+([] if window_met else ['earliest_return'])+['preferred_return','overtime']),
        'weak_boundary_separation_cost':sum(c.get('weak_boundary_separation_cost',0) for c in chosen),
        'small_pocket_road_regret':sum(c.get('pocket_affinity_regret',0) for c in chosen),
        'return_window_met':window_met,'early_return_fallback':'Never reward extra driving solely to reduce an unavoidable early-return shortfall.',
        'dump_fill_shortfall':sum(c['plan'].get('dump_fill_shortfall',0) for c in chosen),
        'planning_section_fragmentation':sum(len({parents.get(s,s) for s in c['sections']}) for c in chosen)-len(set(parents.values())),
        'overtime_first_comparison':{'trucks':len(fewer),'overtime_minutes':round(sum(c['plan']['overtime_seconds'] for c in fewer)/60,1),
            'latest_return_violations':sum(c['plan']['late_seconds']>0 for c in fewer),'solver_stages':status_fewer}}


def replay(candidate,stream,index,cfg,unit,core,anchors,sites,road,pass_edges=None):
    cfg=stream_settings(cfg,stream)
    typed=bool(cfg.get('operating_equipment'))
    rate=RATE if typed else 1.
    route_id=stream[0].upper()+f'-{index:02d}'
    now=clock_seconds(cfg['crew_start']);begin=now
    events=[];legs=[];stops=[];loads=[];geometry=[];stats=Counter();load_index=0
    def event(kind,seconds,**extra):
        nonlocal now
        events.append({'type':kind,'start':clock_label(now),'end':clock_label(now+seconds),'seconds':round(seconds,6),**extra})
        now+=seconds;stats[kind]+=seconds
    def drive(a,b,active,kind):
        path=(pass_edges or {}).get((endpoint_key(a),endpoint_key(b))) if active else None
        if path is None:path=road.route([a,b])
        seconds=measured_seconds(path,cfg,active)
        start=now;event(kind,seconds)
        legs.append({'type':kind,'load':load_index,'seconds':round(seconds,6),'raw_osrm_seconds':path['seconds'],
            'meters':path['meters'],'reversals':path['reversals'],'from':coordinate(a),'to':coordinate(b)})
        if len(path['geometry'])>1:geometry.append({'type':'Feature','properties':{'route':route_id,'load':load_index,'kind':kind},
            'geometry':{'type':'LineString','coordinates':path['geometry']}})
        stats['meters']+=path['meters'];stats['reversals']+=path['reversals']
    event('pretrip',cfg['pretrip_minutes']*60)
    if cfg['fueling_minutes']:event('fueling',cfg['fueling_minutes']*60)
    sequence=[unit[g] for g in candidate['sequence']]
    current=sites['yard'];break_taken=False
    receiver=sites[stream]
    opens=clock_seconds(cfg[stream]['receiver']['opens']);closes=clock_seconds(cfg[stream]['receiver']['closes'])
    for load_index,load in enumerate(candidate['plan']['loads'],1):
        load_begin=now;count=0;start_sequence=len(stops)+1;rf_window=True
        active_before=stats['collection_drive']+stats['pickup']
        for position in range(load['begin'],load['end']):
            g=sequence[position]
            first=position==load['begin']
            drive(current,g['start'],not first,'dispatch' if first and load_index==1 else 'receiver_return' if first else 'collection_drive')
            path=core[g['id']]
            active_seconds=measured_seconds(path,cfg)
            count+=g['count']
            service_start=now
            event('collection_drive',active_seconds,section=g['section'],road=g['road_name'])
            event('pickup',g['count']*cfg['pickup_seconds']*rate,section=g['section'])
            stats['meters']+=path['meters'];stats['reversals']+=path['reversals']
            legs.append({'type':'collection_drive','load':load_index,'section':g['section'],'group':g['id'],
                'seconds':active_seconds,'raw_osrm_seconds':path['seconds'],'meters':path['meters'],'reversals':path['reversals'],
                'from':coordinate(g['start']),'to':coordinate(g['end'])})
            if len(path['geometry'])>1:geometry.append({'type':'Feature','properties':{'route':route_id,'load':load_index,'kind':'collection_drive','group':g['id']},
                'geometry':{'type':'LineString','coordinates':path['geometry']}})
            for offset,ident in enumerate(g['members']):
                a=anchors[ident]
                stops.append({'AddressId':ident,'Address':a['address'],'Stream':stream,'Truck':route_id,'Load':load_index,
                    'PickupType':a.get('pickup_type') or cfg[stream]['equipment'],'CollectionAccess':a.get('source_access','unknown'),
                    'Sequence':len(stops)+1,'Section':g.get('parent_section',g['section']),
                    'WorkArea':g['section'],'RoadPass':g.get('road_pass',g['id']),
                    'Latitude':a['original'][1],'Longitude':a['original'][0],
                    'PickupLatitude':a['coordinate'][1],'PickupLongitude':a['coordinate'][0],
                    'PickupRoad':a.get('road_name') or 'Unnamed site access',
                    'PickupOffsetM':a.get('setback_m'),'AccessBasis':a.get('match_method','named_street'),
                    'TravelBearing':a['bearing'],'Access':('Confirmed pickup road segment' if a.get('match_method')=='confirmed_pickup_road'
                        else 'Confirmed pickup street' if a.get('match_method')=='confirmed_pickup_street'
                        else 'Back lane · modeled access requires review' if a.get('source_access')=='alley' else 'Inferred curbside'),'AccessIssues':'; '.join(a['review']),
                    'EstimatedServiceTime':clock_label(service_start+offset*(cfg['pickup_seconds']*rate+active_seconds/max(g['count'],1)))})
            current=g['end']
        raw_active=stats['collection_drive']+stats['pickup']-active_before
        allowance=max(0,count*60/cfg['active_collection_pickups_per_minute']-raw_active-count*cfg['pickup_seconds']*(1-rate)) if cfg['use_observed_collection_pace'] else 0
        if allowance:event('collection_allowance',allowance,load=load_index)
        drive(current,receiver,False,'to_receiver')
        if now<opens:event('receiver_wait',opens-now)
        arrival=now
        lifts=load['pickups'] if typed else count
        event('unload',cfg[stream]['receiver']['onsite_minutes']*60,receiver=receiver['name'],load=load_index,pickups=lifts)
        rf_window=now<=closes
        loads.append({'load':load_index,'pickups':lifts,'addresses_passed':count,'capacity':candidate['plan']['capacity'],
            'normal_capacity':candidate['plan'].get('normal_capacity',candidate['plan']['capacity']),
            'fill_percent':round(100*lifts/candidate['plan'].get('normal_capacity',candidate['plan']['capacity']),1),
            'minimum_fill_pickups':candidate['plan'].get('minimum_fill_pickups',0),
            'minimum_fill_met':lifts>=candidate['plan'].get('minimum_fill_pickups',0),
            'first_sequence':start_sequence,'last_sequence':len(stops),'start':clock_label(load_begin),
            'receiver_arrival':clock_label(arrival),'unloaded':clock_label(now),'seconds':now-load_begin,
            'receiver_window_met':rf_window,'base_collection_seconds':raw_active,'collection_allowance_seconds':allowance,
            'sections':list(dict.fromkeys(s['Section'] for s in stops[start_sequence-1:]))})
        current=receiver
        if not break_taken:
            event('break',cfg['break_minutes']*60)
            if cfg['unpaid_lunch_minutes']:event('unpaid_lunch',cfg['unpaid_lunch_minutes']*60)
            break_taken=True
    drive(receiver,sites['yard'],False,'yard_return')
    yard_arrival=now
    if cfg['posttrip_minutes']:event('posttrip',cfg['posttrip_minutes']*60)
    elapsed=now-begin;paid=max(elapsed-cfg['unpaid_lunch_minutes']*60,cfg['minimum_paid_hours']*3600)
    active=stats['collection_drive']+stats['pickup']+stats['collection_allowance']
    overtime=max(0,paid-cfg['preferred_paid_hours']*3600)
    late=max(0,yard_arrival-clock_seconds(cfg['latest_return']))
    early=max(0,clock_seconds(cfg['earliest_return'])-yard_arrival)
    preferred_shortfall=max(0,clock_seconds(cfg.get('preferred_return',cfg['earliest_return']))-yard_arrival)
    return {'id':route_id,'stream':stream,'equipment':cfg[stream]['equipment'],'sections':candidate['sections'],
        'planning_put_out_percent':round(rate*100),'addresses_passed':len(stops),'expected_pickups':round(len(stops)*rate,1),
        'planning_sections':list(dict.fromkeys(g.get('parent_section',g['section']) for g in sequence)),
        'pickups':len(stops),'load_count':len(loads),'loads':loads,'events':events,'legs':legs,'stops':stops,
        'geometry':{'type':'FeatureCollection','features':geometry},'start':cfg['crew_start'],
        'return':clock_label(yard_arrival),'yard_arrival_seconds':yard_arrival,
        'elapsed_seconds':elapsed,'paid_seconds':paid,'overtime_seconds':overtime,'late_seconds':late,'early_seconds':early,
        'preferred_return_shortfall_seconds':preferred_shortfall,
        'km':stats['meters']/1000,'pickup_seconds':stats['pickup'],'collection_drive_seconds':stats['collection_drive'],
        'deadhead_seconds':stats['dispatch']+stats['receiver_return']+stats['to_receiver']+stats['yard_return'],
        'unload_seconds':stats['unload'],'break_seconds':stats['break'],'reversals':stats['reversals'],
        'collection_allowance_seconds':stats['collection_allowance'],
        'pace_sensitivity':{str(pace):{'paid_hours':(paid+sum(max(l['base_collection_seconds'],l['pickups']*60/pace)-
            l['base_collection_seconds']-l['collection_allowance_seconds'] for l in loads))/3600,
            'scope':'Same orders and loads; fleet not reoptimized'} for pace in ([cfg['observed_pickups_per_minute_low'],cfg['observed_pickups_per_minute_high']] if cfg['use_observed_collection_pace'] else [])},
        'pickup_time_sensitivity':{str(seconds):{'paid_hours':(paid+len(stops)*(seconds-cfg['pickup_seconds']))/3600,
            'scope':'Same driving, orders and loads; fleet not reoptimized'} for seconds in ([cfg['pickup_seconds_low'],cfg['pickup_seconds_high']] if not cfg['use_observed_collection_pace'] and 'pickup_seconds_low' in cfg else [])},
        'sensitivity_60s_extra_seconds':stats['reversals']*max(0,cfg['reversal_sensitivity_seconds']-cfg['reversal_seconds']),
        'active_pickups_per_minute':len(stops)*rate*60/active if active else None,
        'status':'OVER_LATEST_RETURN' if late else 'UNDERFILLED_DAY' if early else 'OVERTIME' if overtime else 'WITHIN_PREFERRED_DAY',
        'receiver_windows_met':all(l['receiver_window_met'] for l in loads),
        'estimated_seconds_before_replay':candidate['plan']['seconds']}


def full_setout(route,candidate,stream,cfg,unit,core,anchors,sites,road,edges):
    """Hold address order fixed. Re-plan dump positions if the full cart count exceeds capacity."""
    start=clock_seconds(cfg['crew_start']);opens=clock_seconds(cfg[stream]['receiver']['opens'])
    closes=clock_seconds(cfg[stream]['receiver']['closes'])
    if all(l['addresses_passed']<=l['capacity'] for l in route['loads']):
        now=start;receiver_ok=True
        for event in route['events']:
            seconds=event['seconds']
            if event['type']=='pickup':seconds/=RATE
            if event['type']=='receiver_wait':seconds=max(0,opens-now)
            now+=seconds
            if event['type']=='unload':receiver_ok &= now<=closes
        yard_arrival=now-60*cfg['posttrip_minutes']
        return {'elapsed_seconds':now-start,'return':clock_label(yard_arrival),'loads':route['load_count'],'receiver_windows_met':receiver_ok,
                'latest_return_met':yard_arrival<=clock_seconds(cfg['latest_return']),'dump_positions_changed':False}
    from .optimizer import load_plan
    sequence=[unit[k] for k in candidate['sequence']]
    ids=candidate['sequence']
    starts=[g['start'] for g in sequence];ends=[g['end'] for g in sequence]
    enter,_=road.table([sites['yard'],sites[stream]],starts);leave,_=road.table(ends,[sites[stream]])
    joins=[]
    for a,b in zip(ends,starts[1:]):
        path=edges.get((endpoint_key(a),endpoint_key(b)))
        joins.append(measured_seconds(path if path is not None else road.route([a,b]),cfg))
    full_cfg={k:v for k,v in cfg.items() if k!='operating_equipment'}
    plan=load_plan(sequence,{k:measured_seconds(core[k],cfg) for k in ids},joins,dict(zip(ids,enter[0])),dict(zip(ids,leave[:,0])),
        dict(zip(ids,enter[1])),road.route([sites[stream],sites['yard']])['seconds'],full_cfg,stream)
    if not plan:
        return {'elapsed_seconds':None,'return':None,'loads':None,'dump_positions_changed':True,'reason':'A single pickup site exceeds full-participation load capacity.'}
    check=replay({**candidate,'plan':plan},stream,0,full_cfg,unit,core,anchors,sites,road,edges)
    return {'elapsed_seconds':check['elapsed_seconds'],'return':check['return'],'loads':check['load_count'],'receiver_windows_met':check['receiver_windows_met'],
            'latest_return_met':not check['late_seconds'],'dump_positions_changed':True}

def run(partition,cfg,cache,progress=lambda *a:None,*,checkpoint=None):
    cfg=validate_settings(cfg)
    pending = [{'AddressId':p['id'], 'Address':p['address'], 'Section':p['section'],
                'PickupType':p['pickup_type'], 'Latitude':p['lat'], 'Longitude':p['lon'],
                'Reason':p['pickup_hold']} for p in partition['points'] if p.get('pickup_hold')]
    active = partition
    if pending:
        points = [p for p in partition['points'] if not p.get('pickup_hold')]
        if not points:
            raise ValueError('All pickups are on dispatch hold. Clear a pickup hold to calculate a route.')
        active = {**partition, 'points':points, 'partition_hash':digest(
            [partition['partition_hash'], 'routed pickups', sorted(p['id'] for p in points)])}
    require_routable(cfg, active['points'])
    # One pool for the job. Section, equipment and facility phases drain their
    # queues before fleet selection and reuse the same processes afterwards.
    with workers(cfg['local_solver_workers']):
        required={}
        while True:
            try:
                result = _run(active,cfg,cache,progress,required,**({'checkpoint':checkpoint} if checkpoint else {}))
                if not checkpoint and cfg.get('territory_policy')=='productive_blocks' and len(cfg['streams'])==1:
                    from .frontage_refinement import refine
                    from .curb_cleanup import finish_cleanup
                    def price(revised):
                        return _run(active,cfg,cache,progress,checkpoint=revised)
                    result=refine(active,cfg,cache,result,progress,price)
                    result=finish_cleanup(active,cfg,cache,result,progress,price)
                if pending:
                    result['partition_hash'] = partition['partition_hash']
                    result['pending_pickups'] = pending
                    result['status'] = 'PICKUP_ACCESS_PENDING'
                    result['fleet_recommendation_supported'] = False
                    held_ids = {p['AddressId'] for p in pending}
                    source_ids = {p['id'] for p in partition['points']}
                    for stream, validation in result['validation'].items():
                        visited = Counter(s['AddressId'] for r in result['routes'] if r['stream']==stream for s in r['stops'])
                        if visited + Counter(held_ids) != Counter(source_ids):
                            raise ValueError('Each intake address must appear exactly once as routed or pending.')
                        validation.update(routed_exactly_once=validation['exactly_once'], exactly_once=False,
                                          pending_pickups=len(held_ids), all_intake_accounted=True)
                return result
            except NoMeasuredDay as exc:
                if checkpoint:raise
                new=exc.sections-required.keys()
                if not new:
                    raise
                required.update(dict.fromkeys(new,exc.stream))
                progress(None,str(exc)+'. Testing a mapped subdivision for the affected work.')


def _run(partition,cfg,cache,progress,required=None,checkpoint=None):
    from .validation import partition_failure
    failure=partition_failure(partition)
    if failure:raise ValueError(failure)
    partition=equipment_partition(partition)
    road=None;started=perf_counter();timings=[];section_measurements=[]
    allocation_code=allocation_fingerprint()
    solve_settings={k:v for k,v in cfg.items() if not k.endswith('_comparison')}
    def timed(stage,operation,iteration=0):
        begin=perf_counter()
        try:
            value=operation()
            if stage=='section_sequencing':section_measurements.append({'iteration':iteration,**value.get('performance',{})})
            return value
        finally:timings.append({'stage':stage,'iteration':iteration,'wall_seconds':round(perf_counter()-begin,3)})
    try:
        road,groups,anchors,reviews,core,sites,anchor_key=timed('road_preparation',lambda:prepare(partition,cfg,cache,progress))
        parents={f['id']:f['properties']['parent_section'] for f in partition['areas']['features']}
        for g in groups:g['parent_section']=parents[g['section']]
        work_partition=partition;split_audit=[];baseline=None;geography=None
        protect=protect_blocks(cfg)
        productive=cfg.get('territory_policy')=='productive_blocks'
        blocks={g['road_id']:g['frontage_block'] for g in groups if 'frontage_block' in g}
        frontage_changes=[]
        maximum_by_equipment = {
            kind: min(min(daily_capacity(cfg, stream, kind)['maximum'],
                          math.floor(load_limits(cfg, stream, kind)[1] * cfg[stream]['planned_loads'] / RATE))
                      for stream in cfg['streams'])
            for kind in set(section_types(work_partition).values())
        }
        if protect and blocks and not checkpoint:
            frontage_changes=avoid_subdivisions(work_partition,groups,blocks,maximum_by_equipment,required or {})
        while not checkpoint:
            sizes=Counter()
            for g in groups:sizes[g['section']]+=g['count']
            kinds = section_types(work_partition)
            oversized = {s for s, n in sizes.items() if n > maximum_by_equipment[kinds[s]]}
            oversized.update(sizes.keys() & (required or {}).keys())
            if not oversized:break
            if geography is None:
                from partition_app.geography import Geography
                geography=Geography()
            revised,moved,changes=subdivide_overlong(work_partition,groups,anchors,oversized,progress,geography,
                **({'blocks':blocks,'capacities':maximum_by_equipment,'productive':productive} if blocks else {}))
            for change in changes:
                section=change['parent']
                change.update(reason='Equipment daily or planned-load limit',addresses=sizes[section],
                              allowed_addresses=maximum_by_equipment[kinds[section]])
                if section in (required or {}):
                    change['reason']=f'No measured {required[section]} load plan within receiver hours'
            if not any(c['status']=='SHARED_BY_CLEAN_WORK_AREAS' for c in changes):
                raise ValueError('These equipment-specific work areas exceed the planned daily load capacity and have no verified subdivision: '+', '.join(sorted(oversized)))
            work_partition,groups=revised,moved;split_audit.extend(changes)
        if protect and not checkpoint:
            frontage_changes.extend(assign_frontages(work_partition,groups,blocks,maximum_by_equipment))
        if checkpoint:
            from .saved import restore_work_areas
            work_partition,groups=restore_work_areas(partition,groups,checkpoint,cfg)
            split_audit=list(checkpoint['changes'])
            frontage_changes=list(checkpoint.get('frontage_assignments',frontage_changes))
        initial_key=digest([anchor_key,[(g['id'],g['section']) for g in groups]])
        library=timed('section_sequencing',lambda:build_library(work_partition,cfg,cache,road,groups,core,sites,initial_key,progress,
                      previous=checkpoint.get('previous_library') if checkpoint else None))
        previous_plans={};best_iteration=None;iteration_audit=[]
        for iteration in range(4):
            atoms,atom_core,edges,expansion=expand_passes(groups,anchors,core,cfg)
            site_library=timed('pickup_site_gateways',lambda:expand_library(library,atoms,expansion,road,sites,cache,progress),iteration)
            graph,links=timed('adjacency',lambda:adjacency(work_partition,library,road,progress),iteration)
            if checkpoint and checkpoint.get('street_exchange'):
                from .frontage_refinement import connect_measured_frontages
                covers=checkpoint['covers'][cfg['streams'][0]]
                connect_measured_frontages(work_partition,library,road,graph,links,
                                           [checkpoint['incumbent_cover'],*covers] if 'incumbent_cover' in checkpoint else covers)
            plans={};overlong=set();underfilled=set();reduction_seeds=set()
            for stream in cfg['streams']:
                atom_owner={g['id']:g['section'] for g in atoms}
                seeds=[sorted({atom_owner[x] for x in c['sequence']}) for c in previous_plans.get(stream,[])]
                if checkpoint:seeds=checkpoint['memberships'][stream]
                allocation_signature=['fleet-window-7-consolidation',allocation_code,library['key'],solve_settings,stream,links,seeds,
                    [(g['id'],g['section']) for g in groups]]
                if checkpoint:allocation_signature.append(['measured-memberships',checkpoint['covers'][stream]])
                allocation_key=digest(allocation_signature)
                allocation_path=cache/f'routing-{allocation_key}.allocation.json'
                if allocation_path.exists():
                    saved=json.loads(allocation_path.read_text());chosen,search=saved['chosen'],saved['search']
                else:
                    from .facility_search import allocate as allocate_facilities
                    chosen,search=timed(stream+'_allocation',lambda:allocate_facilities(work_partition,cfg,stream,atoms,atom_core,site_library,road,graph,progress,
                        macro=(groups,core,library),seeds=seeds,sites=sites,cache=cache,anchor_key=anchor_key,expansion=expansion,
                        adjacency_links=links,subdivisions=split_audit,
                        **({'proposals_only':True,'seed_covers':checkpoint['covers'][stream],
                            'fixed_memberships':checkpoint.get('street_exchange',False)} if checkpoint else {})),iteration)
                    dump(allocation_path,{'chosen':chosen,'search':search})
                plans[stream]=(chosen,search)
                if whole_sections(cfg):continue
                overlong.update(s for c in chosen if c['plan']['late_seconds']>0 for s in c['sections'])
                underfilled.update(s for c in chosen if c['plan']['early_seconds']>0 or c['plan'].get('dump_fill_shortfall',0)>0
                                   or c['plan'].get('daily_minimum_shortfall',0)>0 for s in c['sections'])
                # Meeting the day window is not a proof that truck count is
                # minimal. Also explore clean rebalancing around the lightest
                # territories, independently of any comparison fleet number.
                lightest=sorted(chosen,key=lambda c:(c['plan']['paid_seconds'],tuple(c['sections'])))[:max(1,math.ceil(len(chosen)/4))]
                reduction_seeds.update(s for c in lightest for s in c['sections'])
            scored=[c for chosen,_ in plans.values() for c in chosen]
            parents={f['id']:f['properties'].get('parent_section',f['id']) for f in work_partition['areas']['features']}
            fragmentation=sum(sum(len({parents.get(s,s) for s in c['sections']}) for c in chosen)-len(set(parents.values()))
                for chosen,_ in plans.values())
            early=sum(c['plan']['early_seconds'] for c in scored)
            objective=(sum(c['plan']['late_seconds'] for c in scored),int(early>0),
                len(scored),sum(c['plan'].get('dump_fill_shortfall',0) for c in scored),sum(c.get('pocket_affinity_regret',0) for c in scored),fragmentation,
                sum(c.get('weak_boundary_separation_cost',0) for c in scored),
                sum(c['plan'].get('daily_minimum_shortfall', 0) for c in scored),
                sum(c['plan']['paid_seconds'] for c in scored),early)
            if productive:
                costs=[fleet_costs(c,parents) for c in scored]
                objective=tuple(sum(v[k] for v in costs) for k in PRODUCTIVE_OBJECTIVES)
            elif protect:
                objective=(fragmentation,sum(c.get('community_count',0) for c in scored),
                    sum(c.get('collection_gap_m',0) for c in scored),len(scored),
                    sum(c.get('added_collection_spread',0) for c in scored),sum(c['plan']['late_seconds'] for c in scored),
                    sum(c['plan']['paid_seconds'] for c in scored),early)
            iteration_audit.append({'iteration':iteration,'work_areas':len(work_partition['areas']['features']),
                'objective':list(objective),'streams':{s:{'trucks':len(p[0]),'early':sum(c['plan']['early_seconds']>0 for c in p[0]),
                    'late':sum(c['plan']['late_seconds']>0 for c in p[0])} for s,p in plans.items()}})
            if best_iteration is None or objective<best_iteration['objective']:
                best_iteration={'objective':objective,'iteration':iteration,'plans':plans,'partition':work_partition,
                    'groups':groups,'atoms':atoms,'atom_core':atom_core,'edges':edges,'links':links,'changes':list(split_audit),'library_key':library['key']}
            previous_plans={s:p[0] for s,p in plans.items()}
            if baseline is None:
                baseline={s:{'trucks':len(p[0]),'late_routes':sum(c['plan']['late_seconds']>0 for c in p[0])} for s,p in plans.items()}
            if whole_sections(cfg) or iteration==3 or checkpoint:break
            counts=Counter(g['section'] for g in groups for _ in g['members'])
            # Operational granularity must allow adjacent work to be rebalanced
            # into useful days. Only mapped clean subdivisions are permitted.
            refine=set(overlong)
            for section in underfilled|reduction_seeds:
                refine.update(s for s in ({section}|graph[section]) if counts[s]>400)
            if not refine:break
            split_key=digest([anchor_key,library['key'],sorted(refine),maximum_by_equipment if productive else None,productive,
                hashlib.sha256(Path(__file__).with_name('work_areas.py').read_bytes()).hexdigest()])
            split_path=cache/f'routing-{split_key}.work-areas.json'
            if split_path.exists():
                saved=json.loads(split_path.read_text(encoding='utf-8'))
                next_partition,next_groups,changes=saved['partition'],saved['groups'],saved['changes']
            else:
                if geography is None:
                    progress(None,'Loading municipal geometry for clean truck-day rebalancing')
                    from partition_app.geography import Geography
                    geography=Geography()
                next_partition,next_groups,changes=timed('clean_subdivision',lambda:subdivide_overlong(work_partition,groups,anchors,refine,progress,geography,
                    **({'blocks':blocks,'capacities':maximum_by_equipment,'productive':True} if productive else {})),iteration)
                dump(split_path,{'partition':next_partition,'groups':next_groups,'changes':changes})
            split_audit.extend(changes)
            if not any(c['status']=='SHARED_BY_CLEAN_WORK_AREAS' for c in changes):break
            work_partition,groups=next_partition,next_groups
            library=timed('section_sequencing',lambda:build_library(work_partition,cfg,cache,road,groups,core,sites,
                digest([anchor_key,[(g['id'],g['section']) for g in groups]]),progress,previous=library),iteration+1)
        # A refinement is an experiment, not permission to discard a better
        # measured fleet. Publish the best complete tested iteration.
        plans=best_iteration['plans'];work_partition=best_iteration['partition'];groups=best_iteration['groups']
        atoms=best_iteration['atoms'];atom_core=best_iteration['atom_core'];edges=best_iteration['edges']
        links=best_iteration['links'];split_audit=best_iteration['changes']
        streams={};routes=[];unit={g['id']:g for g in atoms}
        for stream,(chosen,search) in plans.items():
            selected=[]
            for n,candidate in enumerate(sorted(chosen,key=lambda c:tuple(c['sections'])),1):
                if checkpoint and 'cleanup_drivers' in checkpoint:
                    driver=checkpoint['cleanup_drivers'].get(frozenset(candidate['sections']))
                    if driver is None:
                        raise ValueError('Final cleanup changed a fixed truck territory.')
                    if driver in checkpoint['fixed_trucks']:
                        selected.append(checkpoint['fixed_trucks'][driver])
                        continue
                    n=int(driver.rsplit('-',1)[1])
                progress(None,f"Replaying {stream} truck {n}/{len(chosen)} on local roads")
                from .facilities import case_settings
                facility=candidate.get('facility')
                route_cfg=case_settings(cfg,stream,facility['depot'],facility['receiver']) if facility else cfg
                route_cfg=for_equipment(route_cfg,stream,candidate['pickup_type'])
                route_sites={**sites,**facility['sites']} if facility else sites
                route=timed(stream+'_replay',lambda:replay(candidate,stream,n,route_cfg,unit,atom_core,anchors,route_sites,road,edges),best_iteration['iteration'])
                route['setout_100']=full_setout(route,candidate,stream,route_cfg,unit,atom_core,anchors,route_sites,road,edges)
                route['daily_capacity']=dict(daily_capacity(cfg, stream, route['equipment']))
                route['collection_span_km']=collection_span_km(route['stops'])
                route['daily_minimum_shortfall']=max(0,(route['daily_capacity']['preferred_min'] or 0)-route['addresses_passed'])
                route.update(depot_name=route_cfg['yard']['name'],receiver_name=route_cfg[stream]['receiver']['name'],
                    facility_sites={'yard':route_sites['yard'],stream:route_sites[stream]})
                if facility:route.update(depot_id=facility['depot']['id'],receiver_id=facility['receiver']['id'])
                selected.append(route)
            if checkpoint and 'cleanup_drivers' in checkpoint:
                selected.sort(key=lambda truck:truck['id'])
            routes.extend(selected)
            streams[stream]={'trucks':len(selected),'pickups':sum(r['pickups'] for r in selected),
                'trucks_by_equipment':dict(Counter(r['equipment'] for r in selected)),
                'loads':sum(r['load_count'] for r in selected),'km':sum(r['km'] for r in selected),
                'paid_hours':sum(r['paid_seconds'] for r in selected)/3600,
                'overtime_hours':sum(r['overtime_seconds'] for r in selected)/3600,
                'latest_return':max(r['return'] for r in selected),
                'earliest_return':min(r['return'] for r in selected),
                'underfilled_days':sum(r['early_seconds']>0 for r in selected),
                'before_preferred_return':sum(r['preferred_return_shortfall_seconds']>0 for r in selected),
                'comparison_trucks':cfg.get(stream+'_trucks_comparison'),
                'trucks_above_comparison':len(selected)-cfg[stream+'_trucks_comparison'] if stream+'_trucks_comparison' in cfg else None,
                'average_pickups':sum(r['pickups'] for r in selected)/len(selected),
                'over_latest_return':sum(r['late_seconds']>0 for r in selected),'search':search}
        source_types={p['id']:p['pickup_type'] for p in partition['points']}
        expected=set(source_types);validation={}
        unresolved_access={'property_setback_over_80m','street_name_unmatched','back_lane_pickup_requires_access_verification',
            'oneway_opposite_curb_requires_review','construction_tagged_street_access_proxy',
            'road_direction_replay_mismatch','ambiguous_property_side'}
        pickup_access_supported=not any(unresolved_access.intersection(r['issues']) for r in reviews)
        for stream in streams:
            selected=[r for r in routes if r['stream']==stream]
            counts=Counter(s['AddressId'] for r in selected for s in r['stops'])
            owners=defaultdict(set)
            for r in selected:
                for section in r['sections']:owners[section].add(r['id'])
            contiguous=all(list(dict.fromkeys(s['WorkArea'] for s in r['stops']))==r['sections'] for r in selected)
            block_trucks=defaultdict(set)
            if protect:
                for r in selected:
                    for stop in r['stops']:
                        block=blocks.get(anchors[stop['AddressId']].get('road_id'))
                        if block:
                            block_trucks[r['equipment'],block].add(r['id'])
            validation[stream]={'exactly_once':set(counts)==expected and all(n==1 for n in counts.values()),
                'equipment_matches':all(source_types.get(s['AddressId'])==s['PickupType']==r['equipment'] for r in selected for s in r['stops']),
                'daily_capacity_safe':all(len(r['stops']) <= daily_capacity(cfg, stream, r['equipment'])['maximum'] for r in selected),
                'standard_load_count_met':all(r['load_count']==cfg[stream]['planned_loads'] for r in selected),
                'whole_work_areas':all(len(v)==1 for v in owners.values()),'section_order_contiguous':contiguous,
                'capacity_safe':all(
                    l['pickups'] <= l['capacity'] == load_limits(cfg, stream, r['equipment'])[1]
                    for r in selected for l in r['loads']),
                'minimum_dump_fill_met':all(l['minimum_fill_met'] for r in selected for l in r['loads']),
                'receiver_windows_met':all(r['receiver_windows_met'] for r in selected),
                'latest_return_met':all(r['late_seconds']==0 for r in selected),
                'earliest_return_met':all(r['early_seconds']==0 for r in selected),
                'preferred_day_met':all(r['overtime_seconds']==0 for r in selected),
                'pickup_access_supported':pickup_access_supported,
                'source_ids':len(expected),'serviced_ids':len(counts),
                'final_unload':all(r['loads'] and r['events'][-1]['type'] in {'yard_return','posttrip'} for r in selected)}
            if protect:
                validation[stream].update(local_collection_blocks=len(block_trucks),
                    shared_collection_blocks=[{'equipment':kind,'block':block,'trucks':sorted(owners)}
                        for (kind,block),owners in sorted(block_trucks.items()) if len(owners)>1])
                if checkpoint and checkpoint.get('curb_dividers'):
                    from .curb_cleanup import check_divider_banks
                    check_divider_banks(validation[stream],selected,anchors,blocks,checkpoint['curb_dividers'])
        if not all(v['exactly_once'] and v['equipment_matches'] and v['whole_work_areas'] and v['section_order_contiguous'] and v['capacity_safe'] and v['daily_capacity_safe'] for v in validation.values()):
            raise ValueError('Routing coverage, section ownership, order or load validation failed.')
        # Work-area properties describe their own geometry and demand, never
        # inherited parent totals. Planning features themselves stay untouched.
        work_counts=Counter(g['section'] for g in atoms for _ in g['members'])
        for feature in work_partition['areas']['features']:
            props=feature['properties'];ident=feature['id']
            if props.get('parent_section'):
                feature['properties']={k:props[k] for k in ['id','name','parent_section','pickup_type','shared_equipment_extent','frontage_adjusted','routing_boundary',
                    'frontage_parent','frontage_streets','mapped_parcel_addresses'] if k in props}
                feature['properties'].update(addresses=work_counts[ident],
                    area_km2=round(project(shape(feature['geometry'])).area/1e6,4),operational_work_area=True)
        result={'version':VERSION,'created_at':datetime.now(timezone.utc).isoformat(),
            'partition_key':partition['key'],'partition_hash':partition['partition_hash'],'day':partition.get('day','MONDAY'),
            'settings':cfg,'sites':sites,'streams':streams,'routes':routes,'validation':validation,
            'total_trucks':sum(s['trucks'] for s in streams.values()),'adjacency':links,'access_reviews':reviews,
            'access_summary':dict(Counter(issue for r in reviews for issue in r['issues'])),
            'work_areas':work_partition['areas'],'work_area_changes':split_audit,'before_sharing':baseline,
            'frontage_assignments':frontage_changes,
            'fleet_iterations':iteration_audit,'selected_iteration':best_iteration['iteration'],
            'planning_sections_preserved':True,'road_passes':len(groups),'road_cache':{'requests':road.requests,'hits':road.hits},
            'performance':{'computation_wall_seconds':round(perf_counter()-started,3),'local_solver_workers':worker_count(cfg['local_solver_workers']),
                'phases':timings,'section_searches':section_measurements,
                'fleet_solver_workers':worker_count(cfg.get('fleet_solver_workers',1)),'scope':'Local CPU workers evaluate complete independent alternatives. Road requests and fleet-wide ownership remain coordinated.'},
            'status':('PLANNING_ROUTES' if all(v['minimum_dump_fill_met'] for v in validation.values()) else 'LOAD_UTILIZATION_UNMET') if all(v['earliest_return_met'] and v['latest_return_met'] and v['receiver_windows_met'] for v in validation.values()) else 'TIME_LIMITS_UNMET',
            'fleet_recommendation_supported':all(v['earliest_return_met'] and v['latest_return_met'] and v['standard_load_count_met'] and v['receiver_windows_met'] and v['minimum_dump_fill_met'] for v in validation.values()) and pickup_access_supported,
            'limitations':['Property-to-curb access is inferred. One-way opposite-curb and ambiguous road matches remain explicit.',
                'OSRM car-road connectivity does not certify truck dimensions or field turn restrictions.',
                'Garbage mass is unchecked unless kg per pickup is supplied; the nine-tonne payload and pickup capacity are separate.',
                'Fleet is the best tested connected work-area plan, not a proven global minimum.'],
            'anchor_cache_key':anchor_key,'selected_library_key':best_iteration['library_key']}
        progress(97,'Checking every source ID, load, clock and work-area owner')
        if productive and any(v['shared_collection_blocks'] for v in validation.values()):
            raise ValueError('The measured fleet splits a protected local collection block between trucks.')
        if protect and result['status']=='TIME_LIMITS_UNMET' and all(v['receiver_windows_met'] for v in validation.values()):
            result['status']='PRODUCTIVE_ROUTES_OUTSIDE_RETURN_TARGET' if productive else 'COMMUNITY_ROUTES_OUTSIDE_RETURN_TARGET'
        if not all(v['standard_load_count_met'] for v in validation.values()):
            result['status']='LOAD_COUNT_REVIEW'
            result['limitations'].append('At least one truck had fewer separate pickup sites than its planned loads. The actual nonempty load count is shown.')
        return result
    finally:
        if road:road.close()
