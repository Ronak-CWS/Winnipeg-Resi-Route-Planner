"""Pool complete measured facility alternatives before assigning a whole fleet."""
from collections import Counter
from copy import deepcopy
import json
import math
from .facilities import pairs,case_settings
from .boundary_affinity import TerritoryContact
from .optimizer import fleet_cover,reunion_exchanges,consolidation_candidates
from .settings import clock_seconds,stream_settings,load_limits
from .equipment import RATE,TYPES,daily_capacity,for_equipment,section_types
from .territory import NoMeasuredDay, protect_blocks, whole_sections
from .street_ownership import StreetOwnership
from .workload import connected_capacity_cover


def allocate(partition,cfg,stream,atoms,atom_core,library,road,graph,progress,macro,seeds,sites,cache,anchor_key,expansion,proposals_only=False,seed_covers=(),adjacency_links=(),subdivisions=(),fixed_memberships=False):
    from . import engine
    choices=pairs(cfg,stream)
    ownership=section_types(partition)
    typed=bool(ownership) and all(value in TYPES for value in ownership.values())
    if len(choices)==1 and not typed:
        chosen,search=engine.allocate(partition,cfg,stream,atoms,atom_core,library,road,graph,progress,macro=macro,seeds=seeds)
        depot,receiver=choices[0]
        for candidate in chosen:
            candidate['facility']={'depot':depot,'receiver':receiver,'sites':{'yard':sites['yard'],stream:sites[stream]}}
        return chosen,search
    raw_groups,raw_core,raw_library=macro
    ids=sorted(graph)
    parents={f['id']:f['properties'].get('parent_section',f['id']) for f in partition['areas']['features']}
    contact=(TerritoryContact(adjacency_links,parents,partition.get('boundary_affinities',()),subdivisions)
             if typed and cfg.get('territory_policy')=='productive_blocks' else None)
    street_owners=StreetOwnership(raw_groups,ownership) if contact is not None else None
    counts=Counter(g['section'] for g in atoms for _ in g['members'])
    code=engine.allocation_fingerprint()
    case_contexts=[]
    complete_libraries={}
    # Road requests and cache writes stay in this coordinator. Each bounded
    # worker task evaluates a whole order/load alternative, never half a fleet.
    for number,(depot,receiver) in enumerate(choices,1):
        progress(None,f'{stream.title()}: preparing facility choice {number}/{len(choices)}')
        case=case_settings(cfg,stream,depot,receiver)
        if len(choices)==1:
            case_sites,case_library,fine_library=sites,raw_library,library
        else:
            case_sites={**sites,'yard':road.facility(case['yard']),stream:road.facility(case[stream]['receiver'])}
            case_library=engine.build_library(partition,case,cache,road,raw_groups,raw_core,case_sites,
                engine.digest([anchor_key,[(g['id'],g['section']) for g in raw_groups]]),progress)
            fine_library=engine.expand_library(case_library,atoms,expansion,road,case_sites,cache,progress)
        complete_libraries[case_library['key']]=case_library
        for kind in (sorted(set(ownership.values())) if typed else [None]):
            allowed={s for s in ids if kind is None or ownership[s]==kind}
            def subset(lib):return {**lib,'sections':{s:lib['sections'][s] for s in sorted(allowed)}} if typed else lib
            own_partition={**partition,'areas':{**partition['areas'],'features':[f for f in partition['areas']['features'] if f['id'] in allowed]}}
            case_contexts.append((depot,receiver,for_equipment(case,stream,kind) if kind else case,case_sites,subset(case_library),subset(fine_library),
                own_partition,{s:graph[s]&allowed for s in allowed},[g for g in atoms if g['section'] in allowed],
                [g for g in raw_groups if g['section'] in allowed],kind))
    candidates=[];known=set();stats=[];requested=list(seeds);chosen=None;status=[];fleet_measurements=[]
    previous_cases={}
    cover_seeds=list(seed_covers)
    unchanged_cover_reused=False
    limits=stream_settings(cfg,stream)
    fixed=60*sum(limits[k] for k in ['pretrip_minutes','break_minutes','fueling_minutes','unpaid_lunch_minutes'])
    hard=clock_seconds(cfg['latest_return'])-clock_seconds(cfg['crew_start'])
    pace=max(limits['pickup_seconds'],60/limits['active_collection_pickups_per_minute']) if limits['use_observed_collection_pace'] else limits['pickup_seconds']
    if protect_blocks(cfg) and typed:
        hard=max(clock_seconds(case[stream]['receiver']['closes'])-clock_seconds(cfg['crew_start'])
                 +case_library.get('return',{}).get(stream,0)/case['general_speed_factor']
                 for _,_,case,_,case_library,*_ in case_contexts)
        pace-=limits['pickup_seconds']*(1-RATE)
    maximum=max(1,math.floor((hard-fixed)/pace))
    def optimistic(members):return fixed+sum(counts[s] for s in members)*pace
    for refinement in range(2):
        initial_candidate_count=len(candidates)
        for number,(depot,receiver,case,case_sites,case_library,fine_library,part,eligible_graph,eligible_atoms,eligible_groups,kind) in enumerate(case_contexts,1):
            local_seeds=sorted({tuple(sorted(group)) for group in requested if group and set(group)<=eligible_graph.keys()})
            if refinement and not local_seeds:continue
            identity=depot['id'],receiver['id'],kind
            base_key,prior=previous_cases.get(identity,(None,None))
            progress(None,f'{stream.title()}: evaluating truck territories for facility and equipment choice {number}/{len(case_contexts)}')
            pool_signature=['facility-pool-2',code,case_library['key'],case,stream,base_key,local_seeds]
            if proposals_only:pool_signature.append('measured-memberships')
            key=engine.digest(pool_signature)
            path=cache/f'routing-{key}.facility-pool.json'
            if path.exists():
                saved=json.loads(path.read_text(encoding='utf-8'));pool,stat=saved['candidates'],saved['search']
            else:
                extra={'prior_territories':prior} if refinement else {'prior_territories':{}} if proposals_only else {}
                pool,stat=engine.allocate(part,case,stream,eligible_atoms,atom_core,fine_library,road,eligible_graph,progress,
                    macro=(eligible_groups,raw_core,case_library),seeds=local_seeds,return_candidates=True,**extra)
                if stat.get('evaluation_queues',{}).get('connection_refinement',{}).get('added_orders'):
                    # Equipment subsets share their section records with this
                    # full library. Always checkpoint both equipment types.
                    full=complete_libraries[case_library['key']]
                    engine.dump(cache/f"routing-{full['key']}.library.json",full)
                engine.dump(path,{'candidates':pool,'search':stat})
            if not refinement:
                ranks={}
                for candidate in pool:
                    territory=frozenset(candidate['sections'])
                    rank=engine.territory_priority(candidate)
                    if territory not in ranks or rank<ranks[territory]:ranks[territory]=rank
                previous_cases[identity]=(key,ranks)
            stats.append(stat)
            for candidate in pool:
                identity=(depot['id'],receiver['id'],tuple(candidate['sections']),tuple(candidate['sequence']))
                if identity in known:continue
                known.add(identity)
                candidate=deepcopy(candidate)
                if kind:candidate['pickup_type']=kind
                if contact is not None:
                    members=frozenset(candidate['sections'])
                    candidate['weakly_attached_areas']=list(contact.pockets(members))
                    candidate['street_handoff_cost']=street_owners.cost(members)
                candidate['facility']={'depot':depot,'receiver':receiver,'sites':{'yard':case_sites['yard'],stream:case_sites[stream]}}
                candidates.append(candidate)
        # Candidates are append-only. If every proposed exchange was infeasible
        # or already present, the exact same whole-stream assignment still applies.
        if refinement and len(candidates)==initial_candidate_count and not cover_seeds:
            unchanged_cover_reused=True
            progress(None,f'{stream.title()}: reusing the fleet assignment after checking the proposed exchanges')
            break
        progress(None,f'{stream.title()}: assigning the whole stream across all selected facility choices')
        if protect_blocks(cfg):
            missing=set(ids)-{s for candidate in candidates for s in candidate['sections']}
            if missing:
                raise NoMeasuredDay(missing,stream)
        chosen,status=fleet_cover(ids,candidates,cfg['fleet_search_seconds'],parent_sections=parents,community_first=whole_sections(cfg),productive=cfg.get('territory_policy')=='productive_blocks',cover_seeds=cover_seeds,
            search_workers=cfg.get('fleet_solver_workers',1),metrics=fleet_measurements)
        if refinement or fixed_memberships:break
        exchanges=reunion_exchanges(chosen,graph,parents,counts,maximum)
        exchanges|=consolidation_candidates(chosen,graph,parents,counts,maximum,optimistic,hard)
        if typed and cfg.get('territory_policy')=='productive_blocks':
            fleet=Counter(c['pickup_type'] for c in chosen)
            capacities={}
            for kind in sorted(fleet):
                own={s for s in ids if ownership[s]==kind}
                capacity=min(daily_capacity(cfg,stream,kind)['maximum'],
                             math.floor(load_limits(cfg,stream,kind)[1]*cfg[stream]['planned_loads']/RATE))
                capacities[kind]=capacity
                if math.ceil(sum(counts[s] for s in own)/capacity)<fleet[kind]:
                    proposals=connected_capacity_cover({s:graph[s]&own for s in own},counts,capacity)
                    exchanges.update(proposals)
                    if proposals:cover_seeds.append(proposals)
            exchanges.update(contact.exchanges(chosen,graph,counts,capacities))
        available={frozenset(c['sections']) for c in candidates}
        requested=sorted(sorted(group) for group in exchanges-available)
        if not requested and not cover_seeds:break
        if cover_seeds:cover_seeds.insert(0,[c['sections'] for c in chosen])
    comparison,comparison_status=fleet_cover(ids,candidates,cfg['fleet_search_seconds'],overtime_first=True,parent_sections=parents,community_first=whole_sections(cfg),productive=cfg.get('territory_policy')=='productive_blocks',cover_seeds=cover_seeds,
        search_workers=cfg.get('fleet_solver_workers',1),metrics=fleet_measurements)
    window_met=all(c['plan']['late_seconds']==0 and c['plan']['early_seconds']==0 for c in chosen)
    search={'facility_combinations':len(choices),'facility_search_rounds':refinement+1,
        'unchanged_fleet_cover_reused':unchanged_cover_reused,
        'facility_choice_policy':'Each truck starts/ends at one selected depot and uses one selected receiver for its complete day.',
        'evaluated_orders':sum(s['evaluated_orders'] for s in stats),'feasible_candidates':len(candidates),
        'physical_site_territories':sum(s['physical_site_territories'] for s in stats),
        'local_solver_workers':cfg['local_solver_workers'],'fleet_solver_workers':cfg.get('fleet_solver_workers',1),
        'fleet_solve_phases':fleet_measurements,'facility_evaluations':stats,'solver_stages':status,'return_window_met':window_met,
        'search_method':'Measured full-day facility alternatives, whole-parent territories and reciprocal exchanges; one whole-stream fleet cover',
        'overtime_first_comparison':{'trucks':len(comparison),'overtime_minutes':round(sum(c['plan']['overtime_seconds'] for c in comparison)/60,1),
            'latest_return_violations':sum(c['plan']['late_seconds']>0 for c in comparison),'solver_stages':comparison_status}}
    if protect_blocks(cfg):
        search['territory_policy']=cfg['territory_policy']
        search['territory_costs']={key:sum(c.get(key,0) for c in chosen)
                                   for key in ('community_count','collection_gap_m','added_collection_spread')}
    if contact is not None:
        search['weakly_attached_areas']=sorted(area for c in chosen for area in c['weakly_attached_areas'])
    return chosen,search
