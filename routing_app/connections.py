"""Target only expensive missing section connections, with bounded searches."""
from collections import defaultdict
from functools import lru_cache
import math

from .parallel import bounded_map, section_portfolio_job
from .sections import problem_matrix, measured_variant, expand_variant


def ranked_connections(candidates, stream, cfg, raw, fine, units, connector):
    """Rank actual directed trips. A load break at a seam goes via its receiver."""
    sections = raw['sections']
    yard = ('yard', '', 0)
    receiver = ('receiver', '', 0)
    ranked = {}

    @lru_cache(maxsize=None)
    def facility_minimum(section, role):
        return min(role_costs[role][g['id']] for g in units[section])

    role_costs = {'yard':raw['dispatch'], 'receiver':raw['from_rf'][stream], 'unload':raw['to_rf'][stream]}
    for candidate in candidates:
        order = list(zip(candidate['sections'], candidate['variants']))
        if len(order) < 2:
            continue
        # Earlier screening can represent one entry per road pass. Typed days
        # and final evaluations use one entry per physical pickup site.
        lengths = [len(fine['sections'][s][stream][v]['groups']) for s,v in order]
        if sum(lengths) != len(candidate['sequence']):
            lengths = [len(sections[s][stream][v]['groups']) for s,v in order]
        breaks = {load['end'] for load in candidate['plan'].get('loads', [])[:-1]}
        offset = 0
        for i, (section, choice) in enumerate(order):
            first, end = offset, offset + lengths[i]
            offset = end
            if len(units[section]) < 2:
                continue
            current = sections[section][stream][choice]
            if i and first not in breaks:
                before = ('section', *order[i-1])
                incoming = connector(*order[i-1], section, choice)
            else:
                before = receiver if i else yard
                role = before[0]
                incoming = (role_costs[role][current['groups'][0]] - facility_minimum(section,role)) / cfg['general_speed_factor']
            if i+1 < len(order) and end not in breaks:
                after = ('section', *order[i+1])
                outgoing = connector(section, choice, *order[i+1])
            else:
                after = receiver
                outgoing = (role_costs['unload'][current['groups'][-1]] - facility_minimum(section,'unload')) / cfg['general_speed_factor']
            key = section, before, after
            ranked[key] = max(ranked.get(key,0), incoming + outgoing)
    return sorted(ranked, key=lambda key:(-ranked[key],key))


def improve_connections(candidates, stream, cfg, library, groups, core, macro,
                        road, pool, progress, metrics, connector_seconds=None):
    """Add orders for actual candidate neighbours; retain every old alternative."""
    limit = cfg.get('connection_refinement_limit', 2)
    if not limit or not candidates:
        return set()
    raw_groups, raw_core, raw_library = macro or (groups, core, library)
    by_section = defaultdict(list)
    for group in raw_groups:
        by_section[group['section']].append(group)
    variants = raw_library['sections']
    contexts = {}; queue = {}; metrics.update(searches=0, added_orders=0, queue=queue)
    # Look at a bounded set of efficient promising territories, then the
    # expensive actual connections in those territories. No compass/name rules.
    promising = sorted(candidates, key=lambda c:(c['plan']['late_seconds'],
        c['plan']['paid_seconds']/max(1,len(c['sequence'])),tuple(c['sections'])))[:24]
    @lru_cache(maxsize=None)
    def road_seconds(a, i, b, j):
        if connector_seconds is not None:
            return connector_seconds[a,i,b,j]
        from .engine import measured_seconds
        return measured_seconds(road.route([variants[a][stream][i]['end'],variants[b][stream][j]['start']]),cfg)
    ranked = ranked_connections(promising, stream, cfg, raw_library, library, by_section, road_seconds)
    def tasks():
        for section, source, destination in ranked[:limit*4]:
            if len(contexts)>=limit:
                break
            units=by_section[section]
            before=variants[source[1]][stream][source[2]]['end'] if source[0]=='section' else None
            after=variants[destination[1]][stream][destination[2]]['start'] if destination[0]=='section' else None
            old=variants[section][stream]
            if len(old)>=cfg.get('section_order_limit',4)+limit:
                continue
            ids={g['id']:i for i,g in enumerate(units)}
            origin=raw_library['from_rf'][stream] if source[0]=='receiver' else raw_library['dispatch']
            incoming=(road.table([before],[g['start'] for g in units])[0][0].tolist() if before else
                      [origin[g['id']] for g in units])
            outgoing=(road.table([g['end'] for g in units],[after])[0][:,0].tolist() if after else
                      [raw_library['to_rf'][stream][g['id']] for g in units])
            if not any(map(math.isfinite,incoming)) or not any(map(math.isfinite,outgoing)):
                continue
            # A missing endpoint pair is evidence to try a new order, not
            # permission to skip an interior pass or invent a connection.
            entry=min(range(len(units)),key=lambda i:(incoming[i],i))
            exit=min(range(len(units)),key=lambda i:(outgoing[i],i))
            if any(v['groups'][0]==units[entry]['id'] and v['groups'][-1]==units[exit]['id'] for v in old):
                continue
            incoming_scale=cfg['active_speed_factor'] if before else cfg['general_speed_factor']
            outgoing_scale=cfg['active_speed_factor'] if after else cfg['general_speed_factor']
            def score(v,incoming=incoming,outgoing=outgoing,ids=ids,
                      incoming_scale=incoming_scale,outgoing_scale=outgoing_scale):
                return (v['internal_seconds']+incoming[ids[v['groups'][0]]]/incoming_scale+
                        outgoing[ids[v['groups'][-1]]]/outgoing_scale)
            best=min(map(score,old))
            token=len(contexts)
            matrix=problem_matrix(getattr(road,'cache',None),units,road)
            contexts[token]=(section,units,matrix,score,best)
            seconds=max(1,cfg['search_seconds_per_section']//2)
            metrics['searches']+=1
            yield token,(matrix,
                [v*cfg['active_speed_factor']/incoming_scale for v in incoming],
                [v*cfg['active_speed_factor']/outgoing_scale for v in outgoing],seconds),cfg.get('section_order_limit',4)
    affected=set()
    def checkpoint():
        progress(None,f'{stream.title()}: checking a bounded missing section entry/exit alternative')
    for token,orders,wall in bounded_map(pool,section_portfolio_job,tasks(),checkpoint,ordered=False,metrics=queue):
        metrics.setdefault('worker_task_seconds',0.)
        metrics['worker_task_seconds']+=wall
        section,units,matrix,score,best=contexts[token]
        if len(variants[section][stream])>=cfg.get('section_order_limit',4)+limit:
            continue
        alternatives=[];connectors={}
        for order in orders:
            if any(not math.isfinite(matrix[a,b]) for a,b in zip(order,order[1:])):
                continue
            variant=measured_variant(order,units,raw_core,cfg,road,connectors)
            if all(v['groups']!=variant['groups'] for v in variants[section][stream]) and score(variant)<best-1e-6:
                alternatives.append(variant)
        if not alternatives:
            continue
        variant=min(alternatives,key=lambda v:(score(v),tuple(v['groups'])))
        variants[section][stream].append(variant)
        if macro and library is not raw_library:
            library['sections'][section][stream].append(expand_variant(variant,groups,raw_core,cfg))
        metrics['added_orders']+=1
        affected.add(section)
    return affected
