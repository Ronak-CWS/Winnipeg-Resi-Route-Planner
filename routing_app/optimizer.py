"""Whole-section sequencing, real receiver load breaks and connected fleet cover."""
from collections import defaultdict
import itertools
import math

import numpy as np
from ortools.constraint_solver import pywrapcp, routing_enums_pb2
from ortools.sat.python import cp_model

from .settings import clock_seconds,stream_settings,load_limits
from .equipment import RATE, daily_capacity

EXACT_SECTION_PASSES = 8


def workload_penalty(addresses, target, kind):
    """Address counts are the entire assigned route, including homes without carts."""
    under=max(0,target-addresses)
    over=max(0,addresses-target)
    band=max(1,round(target*(.03 if kind=='ASL' else .02)/10)*10)
    above_band=max(0,over-band)
    near_limit=max(0,over-band-20)
    return math.ceil((4*under**2+over**2+48*above_band**2+80*near_limit**2)/400)


def exact_short_orders(matrix, incoming, outgoing, limit):
    """Best complete order for each reachable entry/exit pair of a small section."""
    def cents(cost):
        return min(10**9,round(float(cost)*100)) if math.isfinite(cost) else None
    n=len(incoming)
    arcs=[[cents(value) for value in row] for row in matrix]
    exits=[cents(value) for value in outgoing]
    complete=[]
    for start,entry in enumerate(incoming):
        entry=cents(entry)
        if entry is None:continue
        states={(1<<start,start):(entry,(start,))}
        for _ in range(1,n):
            following={}
            for (mask,last),(cost,order) in states.items():
                for nxt,arc in enumerate(arcs[last]):
                    if mask & (1<<nxt) or arc is None:continue
                    key=(mask | (1<<nxt),nxt)
                    proposal=(cost+arc,order+(nxt,))
                    if key not in following or proposal<following[key]:
                        following[key]=proposal
            states=following
        for (_,last),(cost,order) in states.items():
            if exits[last] is not None:complete.append((cost+exits[last],order))
    if not complete:raise ValueError('No complete directed order can reach its required endpoints.')
    return [list(order) for _,order in sorted(complete)[:limit]]


def solve_section(matrix, incoming, outgoing, seconds):
    return solve_section_variants(matrix, incoming, outgoing, seconds, limit=1)[0]


def register_section_costs(router, manager, matrix, incoming, outgoing):
    """Use native directed integer lookups within a bounded per-worker footprint."""
    n=len(incoming)
    unreachable=10**9
    if (n+1)**2 <= 1_000_000:
        # RegisterTransitMatrix copies a Python sequence into OR-Tools. Bound
        # the temporary Python integers as well as the native matrix.
        costs=np.empty((n+1,n+1),dtype=np.float64)
        costs[:n,:n]=matrix
        costs[n,:n]=incoming
        costs[:n,n]=outgoing
        np.fill_diagonal(costs,0)
        costs[~np.isfinite(costs)]=unreachable
        np.multiply(costs,100,out=costs)
        np.rint(costs,out=costs)
        np.minimum(costs,unreachable,out=costs)
        return router.RegisterTransitMatrix(costs.astype(np.int64).tolist())

    def cost(i,j):
        a,b=manager.IndexToNode(i),manager.IndexToNode(j)
        value=0 if a==b else incoming[b] if a==n else outgoing[a] if b==n else matrix[a,b]
        return min(unreachable,round(value*100)) if math.isfinite(value) else unreachable
    return router.RegisterTransitCallback(cost)


def solve_section_variants(matrix, incoming, outgoing, seconds, limit=8):
    """One complete asymmetric problem over directed street-side runs."""
    n=len(incoming)
    if n<=EXACT_SECTION_PASSES:
        return exact_short_orders(matrix,incoming,outgoing,limit)
    manager=pywrapcp.RoutingIndexManager(n+1,1,n)
    router=pywrapcp.RoutingModel(manager)
    callback=register_section_costs(router,manager,matrix,incoming,outgoing)
    router.SetArcCostEvaluatorOfAllVehicles(callback)
    found = {}
    def capture():
        # Capture accepted solutions during this search, rather than starting
        # extra searches or shortening the existing per-alternative time limit.
        first = router.NextVar(router.Start(0)).Value()
        first_node = manager.IndexToNode(first)
        value = router.CostVar().Value()
        if len(found) >= limit * 3 and value >= max(v[0] for v in found.values()):
            return
        order = []; index = first
        while not router.IsEnd(index):
            order.append(manager.IndexToNode(index))
            index = router.NextVar(index).Value()
        if len(order) != n:
            return
        pair = (first_node, order[-1])
        candidate = (value, tuple(order))
        if pair not in found or candidate < found[pair]:
            found[pair] = candidate
        if len(found) > limit * 3:
            del found[max(found, key=lambda k: found[k])]
    if limit > 1:
        router.AddAtSolutionCallback(capture)
    params=pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.FromSeconds(seconds)
    solution=router.SolveWithParameters(params)
    if solution is None:
        raise ValueError("The complete directed section could not be sequenced; no arbitrary chunks were substituted.")
    order=[]; index=router.Start(0)
    while not router.IsEnd(index):
        node=manager.IndexToNode(index)
        if node<n: order.append(node)
        index=solution.Value(router.NextVar(index))
    if sorted(order)!=list(range(n)):
        raise ValueError("Section sequencing lost or repeated a street-side run.")
    def reachable(candidate):
        return (math.isfinite(incoming[candidate[0]]) and math.isfinite(outgoing[candidate[-1]]) and
                all(math.isfinite(matrix[a,b]) for a,b in zip(candidate,candidate[1:])))
    if not reachable(order):
        raise ValueError('A section order uses an unreachable directed road connection.')
    alternatives = [order]
    for _, candidate in sorted(found.values()):
        candidate = list(candidate)
        if candidate not in alternatives and reachable(candidate):
            alternatives.append(candidate)
        if len(alternatives) >= limit:
            break
    return alternatives


def fixed_load_breaks(counts, count, cap, leg, initial, rest, closes, return_leg, latest):
    """Find dump positions for three or more planned loads in a fixed pickup order."""
    n = len(counts) - 1
    if count == n:
        return list(range(n + 1))
    previous_end = np.full(n + 1, np.inf)
    previous_end[0] = initial
    previous_cost = np.zeros(n + 1)
    previous_late = np.zeros(n + 1)
    parents = []
    for load_number in range(1, count + 1):
        end = np.full(n + 1, np.inf)
        cost = np.zeros(n + 1)
        late = np.zeros(n + 1)
        parent = np.full(n + 1, -1, dtype=int)
        destinations = [n] if load_number == count else range(load_number, n - count + load_number + 1)
        for b in destinations:
            first = max(load_number - 1, np.searchsorted(counts, counts[b] - math.floor(cap / RATE)))
            a = np.arange(first, b)
            a = a[np.isfinite(previous_end[a])]
            if not a.size:
                continue
            part, penalty = leg(a, np.full_like(a, b), previous_end[a] + (rest if load_number == 2 else 0))
            ends = part['receiver_departure_seconds']
            costs = previous_cost[a] + penalty
            lateness = previous_late[a] + np.maximum(0, ends - closes)
            violations = lateness + (np.maximum(0, ends + return_leg - latest) if b == n else 0)
            j = np.lexsort((ends + costs, violations))[0]
            parent[b], end[b], cost[b], late[b] = a[j], ends[j], costs[j], lateness[j]
        parents.append(parent)
        previous_end, previous_cost, previous_late = end, cost, late
    if not np.isfinite(previous_end[n]):
        return None
    breaks = [n]
    for parent in reversed(parents):
        breaks.append(int(parent[breaks[-1]]))
    return list(reversed(breaks))


def operating_load_plan(sequence,internal,joins,dispatch,to_rf,from_rf,rf_to_yard,settings,stream):
    """Cost nonempty loads between mapped sites at planning participation."""
    cfg=settings[stream];normal,cap=load_limits(settings,stream)
    n=len(sequence)
    if not n:return None
    ids=[g['id'] for g in sequence]
    counts=np.r_[0,np.cumsum([g['count'] for g in sequence])]
    daily = daily_capacity(settings, stream, settings['operating_equipment'])
    addresses_passed = int(counts[-1])
    if addresses_passed > daily['maximum']:
        return None
    roads=np.r_[0,np.cumsum([internal[g] for g in ids])]
    links=np.r_[0,0,np.cumsum(joins)]
    minimum=math.ceil(normal*settings['minimum_dump_fill_percent']/100)
    start=clock_seconds(settings['crew_start'])
    initial=start+60*(settings['pretrip_minutes']+settings['fueling_minutes'])
    rest=(settings['break_minutes']+settings['unpaid_lunch_minutes'])*60
    enter=np.array([dispatch[ids[0]],*[from_rf[g] for g in ids[1:]]])/settings['general_speed_factor']
    leave=np.array([to_rf[g] for g in ids])/settings['general_speed_factor']
    opens,closes=[clock_seconds(cfg['receiver'][k]) for k in ('opens','closes')]
    unload=cfg['receiver']['onsite_minutes']*60
    required=cfg['planned_loads']
    # Screening a single road pass can hide several distinct pickup sites.
    # The coordinator refines this case before it accepts a physical route.
    load_count = min(required, n)
    def leg(a,b,depart):
        addresses=counts[b]-counts[a]
        lifts=np.ceil(addresses*RATE-1e-9).astype(int)
        driving=roads[b]-roads[a]+links[b]-links[a+1]
        dwell=addresses*cfg['pickup_seconds']
        allowance=np.maximum(0,addresses*60/cfg['active_collection_pickups_per_minute']-driving-dwell) if cfg['use_observed_collection_pace'] else 0
        collection=driving+allowance+dwell*RATE
        arrival=depart+enter[a]+collection+leave[b-1]
        wait=np.maximum(0,opens-arrival);end=arrival+wait+unload
        preference=np.maximum(0,minimum-lifts)*settings['dump_shortfall_seconds_per_pickup']+np.maximum(0,lifts-normal)*settings['overflow_seconds_per_pickup']
        return dict(begin=a,end=b,addresses=addresses,pickups=lifts,enter_seconds=enter[a],
            collection_seconds=collection,dump_drive_seconds=leave[b-1],receiver_arrival_seconds=arrival,
            wait_seconds=wait,unload_seconds=np.full(len(b),unload),receiver_departure_seconds=end),preference
    return_leg = rf_to_yard/settings['general_speed_factor']
    if load_count > 2:
        breaks = fixed_load_breaks(counts, load_count, cap, leg, initial, rest, closes, return_leg, clock_seconds(settings['latest_return']))
        if breaks is None:
            return None
        boundaries = [np.array([b]) for b in breaks]
    elif load_count == 2:
        splits = np.arange(1, n)
        boundaries = [np.zeros_like(splits), splits, np.full_like(splits, n)]
    else:
        boundaries = [np.array([0]), np.array([n])]
    legs = []
    pref = 0
    depart = initial
    for index, (a, b) in enumerate(zip(boundaries, boundaries[1:])):
        part, penalty = leg(a, b, depart)
        legs.append(part)
        pref = pref + penalty
        depart = part['receiver_departure_seconds'] + (rest if index == 0 else 0)
    end = depart + return_leg
    score=end+pref
    violation=np.maximum(0,end-clock_seconds(settings['latest_return']))
    feasible=np.ones(len(end),dtype=bool)
    for l in legs:
        violation+=np.maximum(0,l['receiver_departure_seconds']-closes)
        feasible&=l['pickups']<=cap
        if settings.get('territory_policy') in ('whole_sections','productive_blocks'):
            feasible &= l['receiver_departure_seconds'] <= closes
    eligible=np.flatnonzero(feasible)
    if not len(eligible):return None
    # Equal-cost garbage splits can leave very different amounts on the first
    # truckload. Use the preferred range and target only after the clock and
    # existing fill/overflow costs. A one-load day has no choice of dump point.
    first_pickups = legs[0]['pickups'][eligible]
    below_range = np.maximum(0, min(cfg.get('capacity_low', 0), normal) - first_pickups)
    target_gap = np.abs(first_pickups - min(cfg.get('capacity', normal), normal))
    j = int(eligible[np.lexsort((target_gap, below_range, score[eligible], violation[eligible]))[0]])
    loads=[{k:v[j].item() for k,v in l.items()} for l in legs]
    finish=float(end[j])
    elapsed=finish-start+settings['posttrip_minutes']*60
    paid=max(elapsed-settings['unpaid_lunch_minutes']*60,settings['minimum_paid_hours']*3600)
    return dict(loads=loads,seconds=elapsed,paid_seconds=paid,capacity=cap,normal_capacity=normal,
        addresses_passed=addresses_passed,
        workload_penalty=workload_penalty(addresses_passed,min(daily['maximum'], settings.get('workload_target',{}).get(
            settings['operating_equipment'],daily['maximum'])),settings['operating_equipment']),
        daily_minimum_shortfall=max(0,(daily['preferred_min'] or 0)-addresses_passed),load_count_shortfall=required-len(loads),
        minimum_fill_pickups=minimum,dump_fill_shortfall=sum(max(0,minimum-l['pickups']) for l in loads),
        underfilled_dump_count=sum(l['pickups']<minimum for l in loads),load_preference_penalty=float(pref[j]),
        early_seconds=max(0.,clock_seconds(settings['earliest_return'])-finish),late_seconds=max(0.,finish-clock_seconds(settings['latest_return'])),
        preferred_return_shortfall_seconds=max(0.,clock_seconds(settings['preferred_return'])-finish),overtime_seconds=max(0,paid-settings['preferred_paid_hours']*3600))

def load_plan(sequence, internal, joins, dispatch, to_rf, from_rf, rf_to_yard, settings, stream):
    """DP chooses dump positions between physical pickup sites, never mid-site.

    Each index denotes the next run. RF cost replaces the direct collection leg.
    Paid/elapsed full-day clocks include every departure and final unloaded return.
    """
    settings=stream_settings(settings,stream)
    if settings.get('operating_equipment'):
        return operating_load_plan(sequence,internal,joins,dispatch,to_rf,from_rf,rf_to_yard,settings,stream)
    n=len(sequence);cfg=settings[stream];normal,cap=load_limits(settings,stream)
    minimum_fill=math.ceil(normal*settings['minimum_dump_fill_percent']/100)
    if not n or cap<1 or any(g['count']>cap for g in sequence):
        return None
    active=settings['active_speed_factor'];general=settings['general_speed_factor']
    counts=np.r_[0,np.cumsum([g['count'] for g in sequence])]
    work=np.r_[0,np.cumsum([internal[g['id']]+g['count']*settings['pickup_seconds'] for g in sequence])]
    travel=np.r_[0,np.cumsum([0]+list(joins))]
    start=clock_seconds(settings['crew_start'])+60*(settings['pretrip_minutes']+settings['fueling_minutes'])
    opens=clock_seconds(cfg['receiver']['opens']);closes=clock_seconds(cfg['receiver']['closes'])
    unload=cfg['receiver']['onsite_minutes']*60
    dp=np.full(n+1,np.inf);prev=[None]*(n+1);dp[0]=start
    preferences=np.zeros(n+1)
    entries=np.array([from_rf[g['id']]/general for g in sequence],dtype=float)
    entries[0]=dispatch[sequence[0]['id']]/general
    exits=np.array([to_rf[g['id']]/general for g in sequence],dtype=float)
    for b in range(1,n+1):
        a=np.arange(np.searchsorted(counts,counts[b]-cap),b)
        collection=work[b]-work[a]+travel[b]-travel[a+1]
        if settings['use_observed_collection_pace']:
            collection=np.maximum(collection,(counts[b]-counts[a])*60/settings['active_collection_pickups_per_minute'])
        arrival=dp[a]+entries[a]+collection+exits[b-1]
        waiting=np.maximum(0,opens-arrival)
        end=arrival+waiting+unload
        # Carry one daily break after the first dump through every later load.
        after_break=end+np.where(a==0,60*(settings['break_minutes']+settings['unpaid_lunch_minutes']),0)
        quantity=counts[b]-counts[a]
        # A final unload remains mandatory, but a nearly empty final trip is
        # not free in the objective. Keep every score outside the real clock.
        fill=np.maximum(0,min(cfg.get('capacity_low',0),normal)-quantity)*settings['load_underfill_seconds_per_pickup'] if b<n else np.zeros(len(a))
        fill=fill+(np.abs(quantity-min(cfg.get('capacity',normal),normal))*.02 if b<n else 0)
        fill+=np.maximum(0,minimum_fill-quantity)*settings['dump_shortfall_seconds_per_pickup']
        fill+=np.maximum(0,quantity-normal)*settings['overflow_seconds_per_pickup']
        score=after_break+preferences[a]+fill+np.maximum(0,end-closes)*1000
        j=int(np.argmin(score))
        if math.isfinite(score[j]):
            begin=int(a[j]);dp[b]=float(after_break[j])
            preferences[b]=float(preferences[begin]+fill[j])
            prev[b]=(begin,float(entries[begin]),float(collection[j]),float(exits[b-1]),
                     float(arrival[j]),float(waiting[j]),float(end[j]))
    if prev[n] is None:return None
    loads=[];b=n
    while b:
        a,enter,collection,dump_drive,arrival,waiting,end=prev[b]
        loads.append({'begin':a,'end':b,'pickups':int(counts[b]-counts[a]),'enter_seconds':enter,
            'collection_seconds':collection,'dump_drive_seconds':dump_drive,'receiver_arrival_seconds':arrival,
            'wait_seconds':waiting,'unload_seconds':unload,'receiver_departure_seconds':end})
        b=a
    loads.reverse()
    elapsed=float(dp[n])+rf_to_yard/general-start+60*(settings['pretrip_minutes']+settings['fueling_minutes']+
        settings['posttrip_minutes'])
    paid=max(elapsed-settings['unpaid_lunch_minutes']*60,settings['minimum_paid_hours']*3600)
    # The break is inserted after a real dump and before remaining work; replay
    # checks receiver windows with this chronological schedule as well.
    yard_arrival=clock_seconds(settings['crew_start'])+elapsed-60*settings['posttrip_minutes']
    return {'loads':loads,'seconds':elapsed,'paid_seconds':paid,'capacity':cap,
            'normal_capacity':normal,'minimum_fill_pickups':minimum_fill,
            'dump_fill_shortfall':sum(max(0,minimum_fill-l['pickups']) for l in loads),
            'underfilled_dump_count':sum(l['pickups']<minimum_fill for l in loads),
            'load_preference_penalty':float(preferences[n]),
            'early_seconds':max(0,clock_seconds(settings['earliest_return'])-yard_arrival),
            'preferred_return_shortfall_seconds':max(0,clock_seconds(settings.get('preferred_return',settings['earliest_return']))-yard_arrival),
            'overtime_seconds':max(0,paid-settings['preferred_paid_hours']*3600),
            'late_seconds':max(0,yard_arrival-clock_seconds(settings['latest_return']))}


def connected_sets(ids, adjacency, counts, maximum_count, max_sections=10, layer_limit=1200,
                   estimate=None, time_limit=None, seeds=(), rank_estimate=None, locality_rank=None):
    found={frozenset([s]) for s in ids};frontier=set(found)
    ranking=rank_estimate or estimate
    # Bounded connected territories; no geographic nearest-neighbour fake links.
    for _ in range(1,max_sections):
        next_frontier=set()
        for group in sorted(frontier,key=lambda x:tuple(sorted(x))):
            neighbours=set().union(*(adjacency[s] for s in group))-set(group)
            for s in sorted(neighbours):
                candidate=group|{s}
                if (candidate not in found and sum(counts[x] for x in candidate)<=maximum_count
                        and (estimate is None or estimate(candidate)<=time_limit)):
                    next_frontier.add(candidate)
        # Keep a geographically diverse beam at EACH depth. A dense small-area
        # district must not consume the budget before larger connected chains
        # are considered. This limits search, never service coverage.
        if len(next_frontier)>layer_limit:
            ranked=sorted(next_frontier,key=lambda g:(
                locality_rank(g) if locality_rank else (),
                abs(time_limit-ranking(g)) if ranking else -sum(counts[s] for s in g),tuple(sorted(g))))
            by_member={s:iter([g for g in ranked if s in g]) for s in ids}
            retained=set()
            while len(retained)<layer_limit:
                changed=False
                for choices in by_member.values():
                    candidate=next((g for g in choices if g not in retained),None)
                    if candidate is not None:retained.add(candidate);changed=True
                    if len(retained)>=layer_limit:break
                if not changed:break
            next_frontier=retained
        found.update(next_frontier);frontier=next_frontier
        if not frontier:break
    # Finer work areas must not silently remove an earlier tested territory
    # merely because it fell outside a bounded search beam.
    found.update(frozenset(g) for g in seeds if g and set(g)<=set(ids))
    return sorted(found,key=lambda x:(len(x),tuple(sorted(x))))


def section_orders(members, adjacency, costs):
    members=sorted(members)
    visited={members[0]}
    while True:
        expanded=visited|set().union(*(adjacency[s]&set(members) for s in visited))
        if expanded==visited:break
        visited=expanded
    if visited!=set(members):return []
    if len(members)<=4:
        return [list(p) for p in itertools.permutations(members)]
    # The owned territory must be connected. Consecutive collection pieces do
    # not have to share an edge: travel through already served owned territory
    # is legitimate and is charged using the actual road connection.
    orders=[]
    def walk(order,remaining,local):
        if not remaining:
            local.append(order);return
        choices=sorted(remaining,key=lambda x:(costs[order[-1],x],x))
        for nxt in choices[:2]:
            if len(local)>=4:return
            walk(order+[nxt],remaining-{nxt},local)
    # The former global quota was exhausted by the alphabetically first start.
    # Give every possible entry area its own bounded alternatives, then rank
    # them with actual yard/receiver costs in the caller.
    for start in members:
        local=[];walk([start],set(members)-{start},local);orders.extend(local)
    return orders


def territory_connected(members, adjacency):
    members=set(members)
    if not members:return False
    visited={min(members)}
    while True:
        more=visited|set().union(*(adjacency[s]&members for s in visited))
        if more==visited:return visited==members
        visited=more


def cohesive_candidates(ids, adjacency, parents, counts, max_count):
    """Explicitly retain whole parents and their nearby companion work."""
    families=defaultdict(set)
    for s in ids:families[parents.get(s,s)].add(s)
    result=set()
    for family in families.values():
        neighbours=set().union(*(adjacency[s] for s in family))-family
        options=[family,*[family|{n} for n in neighbours],
                 *[family|families[parents.get(n,n)] for n in neighbours]]
        for members in options:
            if len(members)<=10 and sum(counts[s] for s in members)<=max_count and territory_connected(members,adjacency):
                result.add(frozenset(members))
    return result


def reunion_exchanges(chosen, adjacency, parents, counts, max_count, limit=80):
    """Propose paired moves/swaps that reunite planning sections, city-wide.

    Both resulting territories must remain connected. The caller evaluates
    actual entry/exit roads, loads and clocks and re-solves the entire cover;
    these proposals never directly assign a named example to a truck.
    """
    proposals={}
    for a,b in itertools.permutations([set(c['sections']) for c in chosen],2):
        ap={parents.get(s,s) for s in a};bp={parents.get(s,s) for s in b}
        for parent in ap&bp:
            incoming={s for s in b if parents.get(s,s)==parent}
            outgoing=[set(),*[{s} for s in a if parents.get(s,s)!=parent],
                      *[{s for s in a if parents.get(s,s)==p} for p in ap-{parent}]]
            for back in outgoing:
                left=(a|incoming)-back;right=(b-incoming)|back
                if not left or not right or max(len(left),len(right))>10:continue
                if max(sum(counts[s] for s in left),sum(counts[s] for s in right))>max_count:continue
                improvement=len(ap)+len(bp)-len({parents.get(s,s) for s in left})-len({parents.get(s,s) for s in right})
                if improvement<=0 or not territory_connected(left,adjacency) or not territory_connected(right,adjacency):continue
                imbalance=abs(sum(counts[s] for s in left)-sum(counts[s] for s in a))
                key=tuple(sorted([tuple(sorted(left)),tuple(sorted(right))]))
                proposals[key]=(-improvement,imbalance,key)
    result=set()
    for _,_,pair in sorted(proposals.values()):
        if len(result|{frozenset(s) for s in pair})>limit:break
        result.update(frozenset(s) for s in pair)
    return result


def consolidation_candidates(chosen, adjacency, parents, counts, max_count,
                             estimate, time_limit, limit=160, rank_estimate=None):
    """Remove a short truck by absorbing its complete nearby work, or rebalance.

    Count/time bounds only screen proposals. Actual roads, physical-site load
    breaks and a whole-fleet cover decide whether any proposal is used.
    """
    territories=[frozenset(c['sections']) for c in chosen]
    proposals={}
    ranking=rank_estimate or estimate
    def eligible(members):
        return (members and len(members)<=12 and sum(counts[s] for s in members)<=max_count
                and territory_connected(members,adjacency) and estimate(members)<=time_limit)
    def add(groups,priority):
        groups=[frozenset(g) for g in groups if g]
        if not groups or not all(eligible(g) for g in groups):return
        # A complete group of replacement territories stays together in the
        # search budget so pruning cannot retain half of a useful exchange.
        key=tuple(sorted(tuple(sorted(g)) for g in groups))
        fragmentation=sum(len({parents.get(s,s) for s in g}) for g in groups)
        values=[ranking(g) for g in groups]
        proposals[key]=(priority,fragmentation,sum(values),max(values)-min(values),key)
    for a,b in itertools.combinations(territories,2):
        if not set().union(*(adjacency[s] for s in a)).intersection(b):continue
        add([a|b],0)
        # Transfers need not reunite siblings to improve truck utilization.
        for left,right in [(a,b),(b,a)]:
            units=[{s} for s in left]
            units += [{s for s in left if parents.get(s,s)==p} for p in {parents.get(s,s) for s in left}]
            for unit in units:
                add([left-unit,right|unit],1)
    # A truck can disappear by sharing its work among several adjacent trucks.
    # Keep each work area intact; try whole parents before individual pieces.
    donors=sorted(range(len(chosen)),key=lambda i:(chosen[i]['plan']['seconds'],tuple(sorted(territories[i]))))
    for donor in donors:
        remaining=territories[donor]
        neighbours=[i for i,t in enumerate(territories) if i!=donor and
            set().union(*(adjacency[s] for s in remaining)).intersection(t)]
        if not 2<=len(neighbours)<=6:continue
        for whole_parents in [True,False]:
            units=({frozenset(s for s in remaining if parents.get(s,s)==p) for p in {parents.get(s,s) for s in remaining}}
                   if whole_parents else {frozenset([s]) for s in remaining})
            states=[{i:territories[i] for i in neighbours}]
            for unit in sorted(units,key=lambda u:(-sum(counts[s] for s in u),tuple(sorted(u)))):
                expanded={}
                for state in states:
                    for receiver in neighbours:
                        merged=state[receiver]|unit
                        if not eligible(merged):continue
                        new={**state,receiver:merged}
                        key=tuple(tuple(sorted(new[i])) for i in neighbours)
                        expanded[key]=new
                states=sorted(expanded.values(),key=lambda st:(sum(ranking(g) for g in st.values()),
                    max(ranking(g) for g in st.values()),tuple(tuple(sorted(st[i])) for i in neighbours)))[:24]
                if not states:break
            for state in states[:8]:add(list(state.values()),0)
    # Removing a truck sometimes needs both remaining trucks to give up work
    # as well as receive it. Repack neighbouring triples into two connected
    # territories instead of restricting the search to one-way absorption.
    triples=[]
    for indexes in itertools.combinations(range(len(territories)),3):
        union=frozenset().union(*(territories[i] for i in indexes))
        if len(union)>18 or sum(counts[s] for s in union)>2*max_count or not territory_connected(union,adjacency):continue
        triples.append((sum(chosen[i]['plan']['seconds'] for i in indexes),tuple(sorted(union)),union))
    for _,_,union in sorted(triples)[:16]:
        possible=connected_sets(sorted(union),{s:adjacency[s]&union for s in union},counts,max_count,
            max_sections=12,layer_limit=96,estimate=estimate,time_limit=time_limit,rank_estimate=ranking)
        for left in possible:
            right=union-left
            if right and min(left)<min(right) and eligible(right):add([left,right],0)
    result=set()
    for *_,key in sorted(proposals.values()):
        pair={frozenset(g) for g in key}
        if len(result|pair)>limit:continue
        result.update(pair)
    return result


def pocket_affinity_regret(members,adjacency,counts,costs,threshold=100):
    """Excess road connection for a small pocket versus its closest neighbour.

    This is an assignment score, never invented driving time. Capacity/day
    feasibility and fleet count still take precedence over this preference.
    """
    members=set(members);regret=0.
    for pocket in members:
        if counts[pocket]>=threshold:continue
        neighbours=adjacency[pocket]
        owned=neighbours&members
        if not neighbours or not owned:continue
        def road(s):return min(costs.get((pocket,s),math.inf),costs.get((s,pocket),math.inf))
        best=min(map(road,neighbours));assigned=min(map(road,owned))
        if math.isfinite(best) and math.isfinite(assigned):regret+=max(0,assigned-best)
    return round(regret)


def return_window_model(section_ids, candidates):
    """Exact cover using only complete truck days that meet both clock limits."""
    model=cp_model.CpModel()
    on_time={}
    covering={s:[] for s in section_ids}
    for i,c in enumerate(candidates):
        if c['plan']['late_seconds'] or c['plan'].get('early_seconds',0):
            continue
        membership=frozenset(c['sections'])
        if membership in on_time:
            continue
        var=model.NewBoolVar(f'on_time_{i}')
        on_time[membership]=(i,var)
        for section in membership:
            covering[section].append(var)
    for choices in covering.values():
        model.AddExactlyOne(choices)
    return model,on_time


def fleet_costs(candidate, parents):
    plan = candidate['plan']
    early_minutes=math.ceil(plan.get('early_seconds',0)/60)
    spread=math.sqrt(candidate.get('added_collection_spread',0)/max(1,plan.get('addresses_passed',1)))
    productive_cost=(plan.get('workload_penalty',0)+early_minutes+round(early_minutes**2/60)
                     +30*candidate.get('community_count',0)+round(candidate.get('collection_gap_m',0)/15+spread*10))
    pockets=len(candidate.get('weakly_attached_areas', ()))
    # This is a preference between feasible truck days. Gross workload keeps
    # its steep penalty, and the fleet-size objective remains ahead of both.
    productive_cost+=120*pockets+candidate.get('street_handoff_cost',0)
    return {
        'required_loads': plan.get('load_count_shortfall', 0),
        'fragmentation': len({parents[s] for s in candidate['sections']}),
        'community_owners': candidate.get('community_count', 0),
        'collection_gaps': candidate.get('collection_gap_m', 0),
        'trucks': 1,
        'collection_spread': candidate.get('added_collection_spread', 0),
        'late': math.ceil(plan['late_seconds']),
        'overtime': round(plan['overtime_seconds']),
        'dump_fill': plan.get('dump_fill_shortfall', 0),
        'pocket_access': candidate.get('pocket_affinity_regret', 0),
        'weak_seams': candidate.get('weak_boundary_separation_cost', 0),
        'daily_preferred_minimum': plan.get('daily_minimum_shortfall', 0),
        'paid_time': round(plan.get('paid_seconds', plan['seconds'])),
        'early': math.ceil(plan.get('early_seconds', 0)),
        'preferred_return': math.ceil(plan.get('preferred_return_shortfall_seconds', 0)),
        'productive_cost':productive_cost,
        'weakly_attached_areas':pockets,
        'workload': plan.get('workload_penalty',0),
    }


def community_cover_seed(section_ids, candidates, scores):
    """Merge neighbouring groups only when the measured full-day plans improve the cover."""
    singles = {c['sections'][0]: i for i, c in enumerate(candidates) if len(c['sections']) == 1}
    if set(singles) != set(section_ids):
        return None
    ranked = []
    zero = (0,) * len(scores[0])
    for i, candidate in enumerate(candidates):
        members = candidate['sections']
        if len(members) < 2:
            continue
        separate = zip(*(scores[singles[s]] for s in members))
        saving = tuple(sum(column) - cost for column, cost in zip(separate, scores[i]))
        if saving > zero:
            ranked.append((saving, i))
    used = set()
    selected = []
    for _, i in sorted(ranked, key=lambda v: v[0], reverse=True):
        members = candidates[i]['sections']
        if used.isdisjoint(members):
            used.update(members)
            selected.append(i)
    selected.extend(singles[s] for s in section_ids if s not in used)
    return sorted(selected)


PRODUCTIVE_OBJECTIVES=('required_loads','late','trucks','productive_cost','dump_fill','fragmentation',
                       'pocket_access','weak_seams','paid_time')


def measured_cover_hint(candidates,scores,incumbent,portfolios,section_ids):
    """Replace part of an exact-cover hint only with a better measured exact cover."""
    by_group={frozenset(c['sections']):i for i,c in enumerate(candidates)}
    required=set(section_ids)
    chosen=set(incumbent or [])
    for groups in portfolios:
        groups=[frozenset(g) for g in groups]
        if not groups or not all(g in by_group for g in groups):continue
        covered=set.union(set(),*groups)
        if sum(map(len,groups))!=len(covered):continue
        if not chosen and covered==required:
            chosen={by_group[g] for g in groups}
            continue
        prior={i for i in chosen if covered.intersection(candidates[i]['sections'])}
        if not prior or {s for i in prior for s in candidates[i]['sections']}!=covered:continue
        proposed={by_group[g] for g in groups}
        previous=tuple(map(sum,zip(*(scores[i] for i in prior))))
        current=tuple(map(sum,zip(*(scores[i] for i in proposed))))
        if current<previous:chosen=(chosen-prior)|proposed
    return sorted(chosen) if chosen else None


def improve_measured_pairs(candidates, scores, chosen):
    """Resolve avoidable pockets even if CP-SAT times out at a fleet-count tie."""
    groups = [frozenset(c['sections']) for c in candidates]
    lookup = {group:i for i,group in enumerate(groups)}
    containing = defaultdict(list)
    for i, group in enumerate(groups):
        for area in group:
            containing[area].append(i)
    chosen = set(chosen)
    while True:
        best = None
        for i,j in itertools.combinations(sorted(chosen),2):
            if not (candidates[i].get('weakly_attached_areas') or candidates[j].get('weakly_attached_areas')):
                continue
            if candidates[i].get('pickup_type') != candidates[j].get('pickup_type'):
                continue
            union = groups[i] | groups[j]
            anchor = min(union, key=lambda s:(len(containing[s]),s))
            for a in containing[anchor]:
                if a in (i,j) or not groups[a] < union:
                    continue
                b = lookup.get(union-groups[a])
                if b is None:
                    continue
                change = tuple(x+y-u-v for x,y,u,v in zip(scores[a],scores[b],scores[i],scores[j]))
                if change >= (0,)*len(change):
                    continue
                trial = (change,i,j,a,b)
                if best is None or trial < best:
                    best = trial
        if best is None:
            return sorted(chosen)
        _,i,j,a,b = best
        chosen.difference_update((i,j))
        chosen.update((a,b))


def fleet_cover(section_ids, candidates, seconds, overtime_first=False, parent_sections=None,
                search_workers=1, metrics=None, community_first=False, productive=False,cover_seeds=()):
    from time import perf_counter
    from .parallel import worker_count
    requested_workers = search_workers
    effective_workers = worker_count(search_workers)
    measurements = metrics if metrics is not None else []
    parents={s:(parent_sections or {}).get(s,s) for s in section_ids}
    model=cp_model.CpModel()
    # For feasibility, orders serving exactly the same sections are interchangeable
    # once their complete measured day meets the window. The economic model below
    # retains individual orders, loads, facilities and costs.
    solver=cp_model.CpSolver();solver.parameters.num_workers=1
    solver.parameters.random_seed=0
    deadline=perf_counter()+seconds
    def solve(stage, base, limit, problem=model):
        solver.parameters.max_time_in_seconds=limit
        started = perf_counter()
        status = solver.Solve(problem)
        measurements.append({'stage':stage,'status':solver.StatusName(status),
            'requested_workers':requested_workers,'effective_workers':solver.parameters.num_workers,
            'limit_seconds':limit,'base_limit_seconds':base,'reused_seconds':max(0.,limit-base),
            'wall_seconds':round(perf_counter()-started,6),
            'objective':solver.ObjectiveValue() if status in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None,
            'best_bound':solver.BestObjectiveBound()})
        return status
    probe_limit=0.
    probe=None
    if not community_first and not productive:
        strict_model,on_time=return_window_model(section_ids,candidates)
        probe_limit=seconds*.1
        probe=solve('return_window',probe_limit,probe_limit,strict_model)
    if probe==cp_model.UNKNOWN:
        # A timeout is not an infeasibility finding. Spend more of the same
        # fleet budget on the hard window before computing a diagnostic.
        retry_limit=min(seconds*.5,max(0.,deadline-perf_counter()))
        if retry_limit>0:
            solver.parameters.num_workers=effective_workers
            probe=solve('return_window_retry',retry_limit,retry_limit,strict_model)
            probe_limit+=retry_limit
    unused=max(0.,deadline-perf_counter()-(seconds-probe_limit))
    strict=probe in {cp_model.OPTIMAL,cp_model.FEASIBLE}
    solver.parameters.num_workers=effective_workers
    stages=['PRODUCTIVE_BLOCKS'] if productive else ['WHOLE_SECTIONS'] if community_first else ['RETURN_WINDOW_'+solver.StatusName(probe)]
    if productive:
        objectives=list(PRODUCTIVE_OBJECTIVES)
        if overtime_first:objectives.insert(objectives.index('paid_time'),'overtime')
    elif community_first:
        objectives=['fragmentation','community_owners','collection_gaps','trucks','collection_spread','late']
        if overtime_first:objectives.append('overtime')
        objectives.extend(['dump_fill','pocket_access','weak_seams'])
    else:
        objectives=[] if strict else ['late']
        if overtime_first:objectives.append('overtime')
        objectives.extend(['trucks','dump_fill','pocket_access','fragmentation','weak_seams'])
    if not productive and any(c['plan'].get('daily_minimum_shortfall',0)>0 for c in candidates):
        objectives.append('daily_preferred_minimum')
    if not productive:objectives.append('paid_time')
    if not strict:objectives.append('early')
    objectives.append('preferred_return')
    if not overtime_first:objectives.append('overtime')
    if not productive and any(c['plan'].get('load_count_shortfall',0) for c in candidates):
        objectives.insert(0,'required_loads')
    scores=[]
    for candidate in candidates:
        costs=fleet_costs(candidate,parents)
        scores.append(tuple(costs[name] for name in objectives))
    if community_first or productive:
        # Equal memberships use exactly the same coverage rows. Only the best
        # measured order/receiver for the current objective can improve a cover.
        best_order={}
        for i,c in enumerate(candidates):
            sections=frozenset(c['sections'])
            previous=best_order.get(sections)
            if previous is None or scores[i]<scores[previous]:
                best_order[sections]=i
        kept=sorted(best_order.values())
        candidates=[candidates[i] for i in kept]
        scores=[scores[i] for i in kept]
    variables=[model.NewBoolVar(f'c{i}') for i in range(len(candidates))]
    covering={s:[] for s in section_ids}
    for c,var in zip(candidates,variables):
        for section in c['sections']:covering[section].append(var)
        if strict and (c['plan']['late_seconds'] or c['plan'].get('early_seconds',0)):
            model.Add(var==0)
    for options in covering.values():model.AddExactlyOne(options)
    def score(indices):
        return tuple(map(sum,zip(*(scores[i] for i in indices))))
    def hint(indices):
        selected=set(indices)
        model.ClearHints()
        for i,var in enumerate(variables):model.AddHint(var,int(i in selected))
    chosen=None
    if strict:
        chosen=sorted(i for i,var in on_time.values() if solver.Value(var))
    elif community_first or productive:
        chosen=community_cover_seed(section_ids,candidates,scores)
        if productive:
            from .workload import measured_capacity_covers
            proposals=measured_capacity_covers(candidates,min(seconds*.05,3))
            chosen=measured_cover_hint(candidates,scores,chosen,[*cover_seeds,*proposals],section_ids)
    best_score=None if chosen is None else score(chosen)
    if chosen is not None:hint(chosen)
    # Reinvest only elapsed time released by earlier stages. Keep each later
    # stage's share available and one wall-clock deadline for this fleet cover.
    weights={'trucks':.25,'community_owners':.25} if community_first else {'trucks':.45}
    shares=[weights.get(name,.05) for name in objectives]
    scale=min(seconds,(seconds-probe_limit)/sum(shares))
    bases=[share*scale for share in shares]
    for i,name in enumerate(objectives):
        remaining=deadline-perf_counter()
        if remaining<=0:break
        base=bases[i]
        extra=0.
        if name in ('community_owners','trucks','paid_time'):
            extra=min(unused,max(0.,remaining-base-sum(bases[i+1:])))
        limit=min(remaining,base+extra)
        offset=len(set(parents.values())) if name=='fragmentation' else 0
        objective=sum(row[i]*v for row,v in zip(scores,variables) if row[i])-offset
        model.Minimize(objective)
        status=solve(name,base,limit)
        unused=max(0.,unused+base-measurements[-1]['wall_seconds'])
        stages.append(solver.StatusName(status))
        if status in {cp_model.OPTIMAL,cp_model.FEASIBLE}:
            trial=[j for j,v in enumerate(variables) if solver.Value(v)]
            trial_score=score(trial)
            if best_score is None or trial_score<best_score:
                chosen,best_score=trial,trial_score
        elif status!=cp_model.UNKNOWN or chosen is None or not (community_first or productive):
            break
        # Keep the best complete cover even when a phase times out or returns
        # an arbitrary tie. Later objectives can use the remaining time.
        model.Add(objective<=best_score[i]-offset)
        hint(chosen)
    if chosen is None:raise ValueError('No complete section assignment found in the fleet search budget.')
    if productive:
        chosen=improve_measured_pairs(candidates,scores,chosen)
    return [candidates[i] for i in chosen],stages
