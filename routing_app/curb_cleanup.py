"""Tidy a fixed garbage fleet using finite mapped dividers and complete pickup passes."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from math import cos, radians, sin

import numpy as np
import shapely
from shapely.geometry import LineString, shape
from shapely.ops import linemerge, unary_union
from shapely.strtree import STRtree

from partition_app.geography import FORWARD, GEO_DIR, line_parts, project
from .roads import angle, normalized
from .street_ownership import substantial_road




@lru_cache(maxsize=1)
def city_streets():
    segments = defaultdict(list)
    for row in json.loads((GEO_DIR/'roads.json').read_bytes()):
        if row.get('full_name'):
            segments[normalized(row['full_name'])].append(shape(row['the_geom']))
    return segments


def finite_dividers(roads):
    surveyed = defaultdict(list)
    for edge in roads:
        if edge.get('name') and substantial_road(edge['tags']):
            surveyed[normalized(edge['name'])].append(LineString(edge['coords']))
    for name, edges in sorted(surveyed.items()):
        segments = city_streets().get(name)
        if not segments:
            continue
        network = unary_union(segments)
        if network.geom_type == 'MultiLineString':
            network = linemerge(network)
        support = project(unary_union(edges)).buffer(25)
        for part in line_parts(network):
            line = project(part)
            if line.length >= 250 and not line.is_ring:
                # Trim the City centreline to the physically corroborated stretch.
                for corridor in line_parts(line.intersection(support)):
                    if corridor.length >= 250:
                        yield name, corridor


def banks(line, points):
    """Signed local bank and station. A terminal tangent must never extend a street."""
    station = shapely.line_locate_point(line, points)
    centre = shapely.line_interpolate_point(line, station)
    a = shapely.line_interpolate_point(line, np.maximum(0,station-2))
    b = shapely.line_interpolate_point(line, np.minimum(line.length,station+2))
    dx, dy = shapely.get_x(b)-shapely.get_x(a), shapely.get_y(b)-shapely.get_y(a)
    cross = (dx*(shapely.get_y(points)-shapely.get_y(centre)) -
             dy*(shapely.get_x(points)-shapely.get_x(centre)))
    valid = (station>1) & (station<line.length-1) & (np.abs(cross)>np.hypot(dx,dy))
    return station, cross>0, valid


def corridor_offers(review, owners, settled=None):
    """Detect two different established banks before offering the protruding frontages."""
    ids = sorted(review.anchors)
    x,y = FORWARD.transform(*zip(*(review.anchors[i]['original'] for i in ids)))
    points = shapely.points(x,y)
    tree = STRtree(points)
    group_for = {i:g['id'] for g in review.groups for i in g['members']}
    driver = [owners[group_for[i]] for i in ids]
    sizes = Counter(driver)
    found = {}
    for name,line in finite_dividers(review.road_by_id.values()):
        nearby = np.sort(tree.query(line,predicate='dwithin',distance=400))
        if len(nearby)<60:
            continue
        station,left,valid = banks(line,points[nearby])
        banks_by_driver = defaultdict(lambda:[[],[]])
        for j in np.flatnonzero(valid):
            banks_by_driver[driver[nearby[j]]][int(left[j])].append(j)
        dominant = {}
        for truck,sides in banks_by_driver.items():
            side = int(len(sides[1])>len(sides[0]))
            n = len(sides[side])
            if n>=30 and n>=4*len(sides[1-side]):
                dominant[truck] = side
        for a,b in combinations(sorted(dominant),2):
            if dominant[a]==dominant[b] or review.trucks[a]['equipment']!=review.trucks[b]['equipment']:
                continue
            a_right,a_wrong = (banks_by_driver[a][s] for s in (dominant[a],dominant[b]))
            b_right,b_wrong = (banks_by_driver[b][s] for s in (dominant[b],dominant[a]))
            # Evidence on both banks in multiple local blocks. Never bridge an
            # unoccupied reach simply because the municipal street name continues.
            bands = lambda js: Counter(int(station[j]//150) for j in js)
            ba,bb = bands(a_right),bands(b_right)
            shared = sorted(k for k in ba.keys() & bb.keys() if min(ba[k],bb[k])>=3)
            spans = []
            for k in shared:
                if not spans or k-spans[-1][-1]>2:
                    spans.append([])
                spans[-1].append(k)
            for span in spans:
                if len(span)<3:
                    continue
                lo,hi = span[0]*150,(span[-1]+1)*150
                in_span = lambda js:[j for j in js if lo<=station[j]<hi]
                mis_a,mis_b = in_span(a_wrong),in_span(b_wrong)
                if not mis_a and not mis_b:
                    if settled is not None:
                        for correct,other in ((a_right,b),(b_right,a)):
                            for j in in_span(correct):
                                settled[ids[nearby[j]]].add(other)
                    continue
                if len(mis_a)>.10*sizes[a] or len(mis_b)>.10*sizes[b]:
                    continue
                moves = {ids[nearby[j]]:b for j in mis_a}
                moves.update({ids[nearby[j]]:a for j in mis_b})
                support = len(in_span(a_right))+len(in_span(b_right))
                offer = dict(reason='established road divider',road=name,dividers=[name],
                             targets=moves,pair=[a,b],support=support,shared_bands=len(span))
                key = (a,b,name,lo)
                found[key] = offer
    return sorted(found.values(),key=lambda r:(-r['shared_bands'],-r['support'],r['road'],r['pair']))


def short_frontages(review, owners):
    """A tiny minority on one uninterrupted collection street beside its other driver."""
    offers = []
    for graph in review.graphs.values():
        runs = defaultdict(lambda:defaultdict(list))
        neighbours = defaultdict(set)
        for a,b,weight in graph.near:
            if weight>1:
                neighbours[a].add(b)
                neighbours[b].add(a)
        offers.extend(isolated_sites(graph,owners,neighbours))
        for j,run in enumerate(graph.runs):
            if run:
                runs[run][owners[graph.groups[j]['id']]].append(j)
        for by_truck in runs.values():
            if len(by_truck)!=2:
                continue
            small,large = sorted(by_truck,key=lambda t:(sum(graph.groups[j]['count'] for j in by_truck[t]),t))
            minority,majority = by_truck[small],set(by_truck[large])
            moves = {i:large for j in minority for i in graph.groups[j]['members']}
            support = sum(graph.groups[j]['count'] for j in majority)
            if len(moves)>9 or support<3*len(moves):
                continue
            if not all(neighbours[j]&majority for j in minority):
                continue
            offers.append(dict(reason='isolated frontage on a shared street',
                               road=graph.groups[minority[0]]['road_name'],dividers=[],
                               pair=[small,large],targets=moves,support=support))
    return sorted(offers,key=lambda r:(len(r['targets']),-r['support'],r['road'],r['pair']))


def isolated_sites(graph, owners, neighbours):
    """A detached group of up to nine pickups surrounded by one other eligible driver."""
    driver=[owners[g['id']] for g in graph.groups]
    seen=set()
    offers=[]
    for j,source in enumerate(driver):
        if j in seen:
            continue
        site={j}
        pending=[j]
        adjacent=set()
        while pending:
            for k in neighbours[pending.pop()]:
                if driver[k]!=source:
                    adjacent.add(k)
                elif k not in site:
                    site.add(k)
                    pending.append(k)
        seen.update(site)
        count=sum(graph.groups[k]['count'] for k in site)
        surrounding={driver[k] for k in adjacent}
        if count>9 or len(surrounding)!=1 or len(adjacent)<2:
            continue
        support=sum(graph.groups[k]['count'] for k in adjacent)
        if support<3*count:
            continue
        target=surrounding.pop()
        moves={i:target for k in site for i in graph.groups[k]['members']}
        streets=sorted({graph.groups[k]['road_name'] for k in site if graph.groups[k]['road_name']})
        offers.append(dict(reason='detached pickups surrounded by one driver',road=', '.join(streets) or 'Mapped pickup access',
                           dividers=[],pair=[source,target],targets=moves,support=support))
    return offers




def check_divider_banks(validation, routes, anchors, blocks, proofs):
    """Independently check the exact two banks against the replayed stop ownership."""
    expected={(p['equipment'],p['block']):p for p in proofs}
    actual=defaultdict(lambda:defaultdict(list))
    for truck in routes:
        for s in truck['stops']:
            i=s['AddressId']
            key=(truck['equipment'],blocks.get(anchors[i]['road_id']))
            if key in expected:
                actual[key][truck['id']].append(i)
    verified=[]
    unsupported=[]
    for shared in validation['shared_collection_blocks']:
        key=shared['equipment'],shared['block']
        got=sorted(sorted(v) for v in actual[key].values())
        if key in expected and len(got)==2 and got==expected[key]['banks']:
            verified.append({**expected[key],'trucks':shared['trucks']})
        else:
            unsupported.append(shared)
    validation.update(shared_collection_blocks=unsupported,road_divider_blocks=verified)


class CleanupReview:
    def __init__(self, street_review):
        self.street=street_review
        self.groups=street_review.groups
        self.owners={g['id']:street_review.owners[g['section']] for g in self.groups}
        self.group_for={i:g for g in self.groups for i in g['members']}
        self.driver={i:self.owners[g['id']] for i,g in self.group_for.items()}
        self.sites=defaultdict(set)
        self.blocks=defaultdict(set)
        for i,g in self.group_for.items():
            owner=self.driver[i]
            kind=street_review.trucks[owner]['equipment']
            anchor=street_review.anchors[i]
            self.sites[kind,'property',tuple(anchor['original'])].add(i)
            if i in street_review.parcels:
                self.sites[kind,'parcel',street_review.parcels[i]].add(i)
            if g.get('frontage_block'):
                self.blocks[kind,g['frontage_block']].add(i)
        self.current_proofs={(p['equipment'],p['block']):p for v in street_review.result['validation'].values()
                             for p in v.get('road_divider_blocks',[])}

    def check(self, targets, dividers):
        final={**self.driver,**targets}
        groups={}
        affected={self.group_for[i]['id'] for i in targets if targets[i]!=self.driver[i]}
        for g in self.groups:
            if g['id'] not in affected:
                continue
            assignments={final[i] for i in g['members']}
            if len(assignments)!=1:
                raise ValueError('The exchange would cut a directed pickup pass.')
            dest=assignments.pop()
            if self.street.trucks[dest]['equipment']!=self.street.trucks[self.owners[g['id']]]['equipment']:
                raise ValueError('The exchange changes the required truck type.')
            groups[g['id']]=dest
        for ids in self.sites.values():
            if ids & targets.keys() and len({final[i] for i in ids})>1 and any(final[i]!=self.driver[i] for i in ids):
                raise ValueError('The exchange would divide an occupied property.')
        owners={**self.owners,**groups}
        for peers in self.street.alley_peers.values():
            if any(self.owners[a]==self.owners[b] and owners[a]!=owners[b] for a,b in peers):
                raise ValueError('The exchange would separate opposite banks of a served rear lane.')
        proofs=[]
        for (kind,block),ids in self.blocks.items():
            sides=defaultdict(list)
            for i in ids:
                sides[final[i]].append(i)
            if len(sides)<2:
                continue
            banks_ids=sorted(sorted(v) for v in sides.values())
            old=self.current_proofs.get((kind,block))
            if old and old['banks']==banks_ids:
                proofs.append(old)
                continue
            names={normalized(self.street.anchors[i].get('road_name','')) for i in ids}
            if len(sides)!=2 or len(names)!=1 or not names<=dividers:
                raise ValueError('The exchange divides a local collection block away from its mapped divider.')
            # Existing rear-access flags stay with their addresses. The proposed
            # ownership does not relocate a pickup or resolve an access review.
            # A known rear lane itself must never qualify as a street divider.
            anchors = [self.street.anchors[i] for i in ids]
            if any(self.street.road_by_id[a['road_id']]['tags'].get('service')=='alley' or
                   set(a.get('review',())) - {'back_lane_pickup_requires_access_verification'} or
                   (a.get('source_access')=='alley' and 'back_lane_pickup_requires_access_verification'
                    not in a.get('review',())) for a in anchors):
                raise ValueError('The divider has ambiguous pickup direction or a confirmed rear lane.')
            first,second=banks_ids
            bearings=lambda row:{self.street.anchors[i]['bearing'] for i in row}
            if any(angle(a,b)<105 for a in bearings(first) for b in bearings(second)):
                raise ValueError('Two drivers would collect the same curb on the divider.')
            # Verify the properties themselves lie on opposite banks. Opposing
            # travel arrows alone cannot distinguish these from a curved loop.
            heading=radians(self.street.anchors[first[0]]['bearing'])
            for row,sign in ((first,1),(second,-1)):
                for i in row:
                    anchor=self.street.anchors[i]
                    x,y=FORWARD.transform(*anchor['original'])
                    px,py=FORWARD.transform(*anchor['coordinate'])
                    offset=(x-px)*cos(heading)-(y-py)*sin(heading)
                    if sign*offset<=1.5:
                        raise ValueError('The served properties do not form two distinct banks of the divider.')
            proofs.append(dict(equipment=kind,block=block,road=names.pop(),banks=banks_ids))
        return groups,proofs

    def connected(self, trial):
        """Each transferred set must connect to work the recipient already serves on this bank."""
        for graph in self.street.graphs.values():
            moved={j for j,g in enumerate(graph.groups) if g['id'] in trial}
            if not moved:
                continue
            dest=[trial.get(g['id'],self.owners[g['id']]) for g in graph.groups]
            peers=defaultdict(set)
            reached=set()
            for a,b,weight in graph.near:
                if weight<=1 or dest[a]!=dest[b]:
                    continue
                if a in moved and b in moved:
                    peers[a].add(b)
                    peers[b].add(a)
                elif a in moved or b in moved:
                    reached.add(a if a in moved else b)
            pending=list(reached)
            while pending:
                new=peers[pending.pop()]-reached
                reached.update(new)
                pending.extend(new)
            if reached!=moved:
                return False
        return True

    def protects_other_runs(self, trial, dividers):
        """Reject an automatic repair that creates a new owner on a different continuous run."""
        for graph in self.street.graphs.values():
            before=defaultdict(set)
            after=defaultdict(set)
            for j,g in enumerate(graph.groups):
                run=graph.runs[j]
                if run and normalized(g['road_name'] or '') not in dividers:
                    before[run].add(self.owners[g['id']])
                    after[run].add(trial.get(g['id'],self.owners[g['id']]))
            if any(len(after[k])>len(v) for k,v in before.items()):
                return False
        return True


def changes_for(owners, targets):
    return {i:t for i,t in targets.items() if owners[i]!=t}


def size_check(check, moves, cfg):
    sizes=Counter(check.driver.values())
    for i,truck in moves.items():
        sizes[check.driver[i]]-=1
        sizes[truck]+=1
    for truck,n in sizes.items():
        kind=check.street.trucks[truck]['equipment']
        maximum=cfg['garbage']['daily_capacity'][kind]['maximum']
        if n<=0 or n>maximum:
            raise ValueError(f'{truck} would have {n} addresses with a daily maximum of {maximum}.')


def validate_replay(before, after, moves):
    """Verify the actual published drivers, every unchanged pickup anchor, and real truck days."""
    from .settings import clock_seconds
    old={r['id']:r for r in before['routes']}
    new={r['id']:r for r in after['routes']}
    if old.keys()!=new.keys() or any(old[t]['equipment']!=r['equipment'] for t,r in new.items()):
        raise ValueError('The measured cleanup changed the fleet.')
    frozen={k for k in ('anchor_cache_key','access_summary') if k in before}
    if any(before[k]!=after.get(k) for k in frozen):
        raise ValueError('The measured cleanup changed pickup access.')
    expected={s['AddressId']:moves.get(s['AddressId'],t) for t,r in old.items() for s in r['stops']}
    actual={s['AddressId']:t for t,r in new.items() for s in r['stops']}
    validation=after['validation']['garbage']
    if expected!=actual or not all(validation[k] for k in
        ('exactly_once','equipment_matches','whole_work_areas','section_order_contiguous','capacity_safe',
         'daily_capacity_safe','final_unload')) or validation.get('shared_collection_blocks'):
        raise ValueError('The measured cleanup did not match the checked addresses, owners and capacities.')
    affected=set(moves.values())|{t for t,r in old.items() if any(s['AddressId'] in moves for s in r['stops'])}
    earliest=clock_seconds(after['settings']['earliest_return'])
    latest=clock_seconds(after['settings']['latest_return'])
    outcome={}
    for truck in sorted(affected):
        a,b=old[truck],new[truck]
        if (b['late_seconds']>a['late_seconds'] or not b['receiver_windows_met'] or
            b['load_count']!=after['settings']['garbage']['planned_loads'] or
            any(not load['minimum_fill_met'] for load in b['loads'])):
            raise ValueError(f'{truck} could not keep its measured return ceiling or required disposal visits and fill.')
        return_seconds=b['yard_arrival_seconds']
        outcome[truck]={'before_addresses':a['addresses_passed'],'addresses':b['addresses_passed'],
                        'before_return':a['return'],'return':b['return'],
                        'pickups_per_load':[l['pickups'] for l in b['loads']],
                        'in_window':earliest<=return_seconds<=latest}
    if any(old[t]!=new[t] for t in old.keys()-affected):
        raise ValueError('A truck outside the exchange changed its saved sequence.')
    return outcome


def finish_cleanup(active, cfg, cache, incumbent, progress, price):
    """Offer disjoint local repairs after fleet selection and price their fixed memberships together."""
    from .frontage_refinement import StreetReview, price_exchange
    from .saved import saved_library
    from .roads import inventory
    if cfg.get('streams')!=['garbage'] or cfg.get('territory_policy')!='productive_blocks' or len(incumbent['routes'])<2:
        return incumbent
    progress(None,'Checking the final truck ownership along mapped streets and neighbouring frontages')
    raw,groups,anchors=saved_library(incumbent,cache)
    street=StreetReview(incumbent,groups,anchors,inventory(cache,progress)['roads'])
    check=CleanupReview(street)
    from .block_exchange import block_offers, through_streets
    from .frontage_refinement import frontage_reference
    settled = defaultdict(set)
    offers = corridor_offers(street, check.owners, settled)
    streets = through_streets(city_streets(), street.road_by_id.values())
    barriers = STRtree(frontage_reference()[1])
    offers.extend(block_offers(street, check.owners, streets, barriers))
    offers.extend(short_frontages(street, check.owners))
    audit = {'accepted': [], 'deferred': [], 'comparisons': [], 'trucks': {}, 'changes': []}
    portfolios = cleanup_portfolios(check, cfg, offers, settled, audit)
    if not portfolios:
        return {**incumbent, 'curb_cleanup': audit}

    def measure(batch):
        moves = {i:t for row in batch for i,t in changes_for(check.driver, row['targets']).items()}
        names = {name for row in batch for name in row['dividers']}
        trial, proofs = check.check(moves, names)
        progress(None, 'Measuring fixed truck days for ' + ', '.join(row['road'] for row in batch))
        result = price_exchange(active, cfg, street, raw, incumbent, trial, price, curb_dividers=proofs)
        clocks = validate_replay(incumbent, result, moves)
        return result, clocks

    result, chosen, clocks = select_measured(portfolios, measure, cfg, incumbent, audit)
    audit['accepted'] = [offer_summary(row) for row in chosen]
    audit['trucks'] = clocks
    audit['changes'] = sorted(({'AddressId': i, 'from': check.driver[i], 'to': t}
                               for row in chosen for i,t in row['targets'].items()), key=lambda x:x['AddressId'])
    if 'street_ownership_review' in incumbent:
        result['street_ownership_review'] = incumbent['street_ownership_review']
    return {**result, 'curb_cleanup': audit}


def offer_summary(row):
    fields = ('reason', 'road', 'pair', 'blocks', 'assignment', 'dividers')
    return {**{key:row[key] for key in fields if key in row}, 'addresses_moved':len(row['targets'])}


def cleanup_portfolios(check, cfg, offers, settled, audit):
    """Keep the physical boundary fixed while considering all feasible driver orientations."""
    busy = set()
    portfolios = {}
    for n, offer in enumerate(offers):
        pair = tuple(sorted(offer['pair']))
        key = (pair, tuple(offer['blocks'])) if 'blocks' in offer else (pair, n)
        if key not in portfolios and busy.intersection(pair):
            continue
        moves = offer['targets']
        if not moves:
            continue
        try:
            size_check(check, moves, cfg)
            if any(t in settled.get(i, ()) for i,t in moves.items()):
                raise ValueError('The change would reintroduce a pickup on the wrong bank of an intact road boundary.')
            permitted = set(offer['dividers'])
            trial, _ = check.check(moves, permitted)
            if not check.connected(trial) or not check.protects_other_runs(trial, permitted):
                raise ValueError('The transfer would detach pickups or split another continuous street.')
        except ValueError as exc:
            audit['deferred'].append({**offer_summary(offer), 'detail':str(exc)})
            continue
        portfolios.setdefault(key, []).append(offer)
        busy.update(pair)
    return list(portfolios.values())


def select_measured(portfolios, measure, cfg, incumbent, audit):
    """Compare complete days. Every priced cover always includes every driver and address."""
    from .frontage_refinement import measured_operating_score
    best = {}
    baseline_scores = {}
    fallback = (incumbent, [], {})
    fallback_gain = (0, 0)
    latest_batch = []
    latest_result = incumbent
    latest_clocks = {}
    latest_acceptable = False

    def attempt(batch):
        nonlocal latest_batch, latest_result, latest_clocks, latest_acceptable, fallback, fallback_gain
        try:
            result, clocks = measure(batch)
        except (ValueError, RuntimeError) as exc:
            audit['deferred'].append({'roads':[r['road'] for r in batch], 'detail':str(exc)})
            return False
        latest_result, latest_clocks, latest_batch = result, clocks, list(batch)
        latest_acceptable = True
        total_gain = 0
        for offer in batch:
            pair = tuple(sorted(offer['pair']))
            routes = [r for r in result['routes'] if r['id'] in pair]
            if pair not in baseline_scores:
                original = [r for r in incumbent['routes'] if r['id'] in pair]
                baseline_scores[pair] = measured_operating_score(original, cfg)
            score = measured_operating_score(routes, cfg)
            km = sum(r['km'] for r in routes)
            # The existing frontage cost counts each minority pickup once. For an
            # entire block, its smaller incumbent row is the improvement in either
            # orientation. Moving more houses cannot earn extra credit.
            consolidated = offer.get('minority', len(offer['targets']))
            gain = baseline_scores[pair] + consolidated - score
            comparison = {**offer_summary(offer), 'operating_score':round(score, 3),
                 'unchanged_operating_score':round(baseline_scores[pair], 3),
                 'minority_addresses_resolved':consolidated, 'net_improvement':round(gain, 3),
                 'km':round(km, 3), 'trucks':{t:clocks[t] for t in pair}}
            audit['comparisons'].append(comparison)
            if gain <= 0:
                latest_acceptable = False
                continue
            total_gain += gain
            rank = round(-gain, 6), round(km, 3), len(offer['targets'])
            if pair not in best or rank < best[pair][0]:
                best[pair] = rank, offer
        if latest_acceptable and (round(total_gain, 6), len(batch)) > fallback_gain:
            fallback_gain = round(total_gain, 6), len(batch)
            fallback = result, list(batch), clocks
        return True

    # At most four orientations per pair. Independent pairs can share the same
    # full-fleet replay; keep real clocks for each. Retry a failed group separately.
    for index in range(max(map(len, portfolios))):
        batch = [options[index] for options in portfolios if index < len(options)]
        if not attempt(batch) and len(batch) > 1:
            for row in batch:
                attempt([row])
    winners = [offer for _,offer in best.values()]
    if not winners:
        return incumbent, [], {}
    if {id(r) for r in latest_batch} != {id(r) for r in winners}:
        if not attempt(winners) or not latest_acceptable:
            # A previously tested cover can only be retained if EVERY pair won
            # against its original routes, including in that combined replay.
            return fallback
    return latest_result, winners, latest_clocks
