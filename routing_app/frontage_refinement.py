"""Geographic evidence and complete measured alternatives for street-level exchanges."""
from collections import Counter, defaultdict
from functools import lru_cache
import json

import shapely
from shapely.geometry import LineString, MultiLineString, Point, mapping, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree

from partition_app.geography import GEO_DIR, line_parts, polygon_parts, project
from .street_ownership import FrontageExchange, street_runs
from .territory import residential_blocks
from .optimizer import workload_penalty
from .neighbour_exchange import NeighbourExchange


@lru_cache(maxsize=1)
def frontage_reference():
    parcels = []
    for r in json.loads((GEO_DIR/'parcels.json').read_bytes()):
        parcels.extend(polygon_parts(shapely.make_valid(shape(r.get('location') or r['geometry']))))
    physical = json.loads((GEO_DIR/'physical_features.geojson').read_bytes())['features']
    barriers = [project(shape(f['geometry'])) for f in physical if f['properties']['category'] in
                {'railway','waterway','water_area','controlled_road','high_speed_road'}]
    planning=json.loads((GEO_DIR/'planning_features.geojson').read_bytes())['features']
    alleys=STRtree([part for f in planning if f['properties']['category']=='alley'
                    for part in line_parts(project(shape(f['geometry'])))])
    return STRtree(parcels), barriers, alleys


def backing_pairs(groups, anchors, parcels, parcel_tree, alleys):
    """Find opposing serviced parcels that share a finite length of a mapped rear lane."""
    sites=defaultdict(lambda:defaultdict(list))
    projected={}
    for g in groups:
        for ident in g['members']:
            anchor=anchors[ident]
            if anchor.get('source_access')!='alley' or ident not in parcels:
                continue
            key=parcels[ident]
            if key not in projected:
                projected[key]=project(parcel_tree.geometries[key])
            parcel=projected[key]
            point=project(Point(anchor['original']))
            for j in alleys.query(point,predicate='dwithin',distance=65):
                line=alleys.geometries[j]
                if parcel.distance(line)>7 or line.intersection(parcel.buffer(7)).length<10:
                    continue
                d=line.project(point)
                if d<2 or line.length-d<2:continue
                a,b=line.interpolate(d-1),line.interpolate(d+1)
                side=(b.x-a.x)*(point.y-a.y)-(b.y-a.y)*(point.x-a.x)
                sites[int(j)][side>0].append((d,g['id']))
    result=set()
    for sides in sites.values():
        for d,a in sides.get(True,()):
            for e,b in sides.get(False,()):
                if a!=b and abs(d-e)<=14:result.add(tuple(sorted((a,b))))
    return result


class StreetReview:
    def __init__(self, result, groups, anchors, roads):
        self.result = result
        self.groups = groups
        self.anchors = anchors
        self.road_by_id = {r['id']:r for r in roads}
        self.trucks = {r['id']:r for r in result['routes']}
        self.owners = {s:r['id'] for r in result['routes'] for s in r['sections']}
        self.features = {f['id']:f for f in result['work_areas']['features']}
        runs = street_runs(roads)
        blocks = residential_blocks(groups, roads)
        for g in groups:
            if g['road_id'] in runs:
                g['street_run'] = runs[g['road_id']]
            if g['road_id'] in blocks:
                g['frontage_block'] = blocks[g['road_id']]
        self.parcel_tree, barriers, alleys = frontage_reference()
        ids = sorted(anchors)
        hits = self.parcel_tree.query(shapely.points([anchors[i]['original'] for i in ids]), predicate='intersects')
        self.parcels = {}
        for i,j in hits.T:
            key = ids[i]
            if key not in self.parcels or self.parcel_tree.geometries[j].area < self.parcel_tree.geometries[self.parcels[key]].area:
                self.parcels[key] = int(j)
        self.graphs = {}
        self.alley_peers={}
        for kind in sorted({r['equipment'] for r in result['routes']}):
            own = [g for g in groups if self.trucks[self.owners[g['section']]]['equipment']==kind]
            self.graphs[kind] = FrontageExchange(own,anchors,roads,self.parcels,barriers)
            self.alley_peers[kind]=backing_pairs(own,anchors,self.parcels,self.parcel_tree,alleys)
            for a,b in self.alley_peers[kind]:
                self.graphs[kind].near.append((self.graphs[kind].index[a],self.graphs[kind].index[b],140))

    def metrics(self, kind, ownership):
        graph = self.graphs[kind]
        owners = [ownership[g['id']] for g in graph.groups]
        shared = defaultdict(Counter)
        for g,o in zip(graph.groups,owners):
            if g.get('street_run'):
                shared[g['street_run']][o] += g['count']
        conflicts = {run:counts for run,counts in shared.items() if len(counts)>1}
        handoffs = sum(len(x)-1 for x in conflicts.values())
        minority = sum(sum(x.values())-max(x.values()) for x in conflicts.values())
        seam = sum(w for a,b,w in graph.near if owners[a] != owners[b])
        return {'split_runs':len(conflicts),'extra_drivers':handoffs,'minority_addresses':minority,'frontage_cut_weight':seam,
                'opposing_alley_handoffs':sum(ownership[a]!=ownership[b] for a,b in self.alley_peers[kind])}

    def choose(self, cfg, stream, progress):
        original = {g['id']:self.owners[g['section']] for g in self.groups}
        proposed = {}
        audit = []
        for kind, graph in self.graphs.items():
            owners = [original[g['id']] for g in graph.groups]
            before = self.metrics(kind,original)
            candidates = []
            target = cfg['workload_target'][kind]
            maximum = cfg[stream]['daily_capacity'][kind]['maximum']
            for pair in graph.pairs(owners):
                progress(None, f'Checking street ownership for {pair[0]} and {pair[1]}')
                old_sizes = [self.trucks[t]['addresses_passed'] for t in pair]
                old_work = sum(workload_penalty(n,target,kind) for n in old_sizes)
                for trial in graph.proposals(owners,pair,maximum,target,kind):
                    after = self.metrics(kind,{**original,**trial})
                    sizes = Counter()
                    for g in graph.groups:
                        if g['id'] in trial:
                            sizes[trial[g['id']]] += g['count']
                    gain = (100*(before['extra_drivers']-after['extra_drivers'])
                            + before['minority_addresses']-after['minority_addresses']
                            + (before['frontage_cut_weight']-after['frontage_cut_weight'])/2
                            + old_work-sum(workload_penalty(n,target,kind) for n in sizes.values()))
                    if gain <= 0 or after['extra_drivers']>before['extra_drivers'] or after['opposing_alley_handoffs']>before['opposing_alley_handoffs']:
                        continue
                    candidates.append((gain,pair,trial,{'pair':list(pair),'before_counts':old_sizes,
                        'proposed_counts':[sizes[t] for t in pair],'handoffs_removed':before['extra_drivers']-after['extra_drivers'],
                        'neighbour_contact_gain':before['frontage_cut_weight']-after['frontage_cut_weight']}))
            busy=set()
            for _,pair,trial,record in sorted(candidates,key=lambda v:(-v[0],v[1])):
                if busy.isdisjoint(pair):
                    proposed.update(trial)
                    audit.append(record)
                    busy.update(pair)
        return proposed,audit

    def neighbours(self, original):
        from .territory import neighbourhood_index
        places,names=neighbourhood_index()
        ids=sorted(self.anchors)
        hits=places.query(shapely.points([self.anchors[i]['original'] for i in ids]),predicate='intersects')
        source={ids[i]:names[j] for i,j in hits.T}
        return {kind:NeighbourExchange(graph,[original[g['id']] for g in graph.groups],
                    [Counter(source[i] for i in g['members'] if i in source) for g in graph.groups],
                    [(graph.index[a],graph.index[b]) for a,b in self.alley_peers[kind]])
                for kind,graph in self.graphs.items()}

    def prepare_exchange(self, assignment):
        """Keep source planning footprints intact. A shared piece shows its actual parcels and service roads."""
        groups = []
        by_area = defaultdict(lambda:defaultdict(list))
        for g in self.groups:
            driver = assignment.get(g['id'], self.owners[g['section']])
            by_area[g['section']][driver].append(g)
        features = []
        memberships = defaultdict(list)
        children = []
        for area, by_driver in by_area.items():
            feature = self.features[area]
            if len(by_driver)==1:
                owner, units = next(iter(by_driver.items()))
                features.append(feature)
                groups.extend(units)
                memberships[owner].append(area)
                continue
            split = []
            for ix,(owner,units) in enumerate(sorted(by_driver.items()),1):
                section = f'{area}-F{ix}'
                ids = [i for g in units for i in g['members']]
                located = {self.parcels[i] for i in ids if i in self.parcels}
                parcels = unary_union([self.parcel_tree.geometries[j] for j in sorted(located)])
                roads = sorted({g['road_id'] for g in units})
                lines = MultiLineString([self.road_by_id[r]['coords'] for r in roads])
                properties = {**feature['properties'],'id':section,'addresses':len(ids),'address_count':len(ids),
                              'frontage_adjusted':True,'frontage_parent':area,'frontage_streets':sorted({g['road_name'] for g in units}),
                              'mapped_parcel_addresses':sum(i in self.parcels for i in ids),
                              'area_km2':round(project(parcels).area/1e6,5)}
                # A street footprint describes the surveyed parcels. Unmatched
                # properties remain visible at their original points and pickup anchors.
                features.append({'type':'Feature','id':section,'properties':properties,
                                 'geometry':mapping(parcels if not parcels.is_empty else lines),
                                 'pickup_roads':mapping(lines)})
                memberships[owner].append(section)
                groups.extend({**g,'section':section} for g in units)
                split.append(section)
            children.append({'parent':area,'children':split,'status':'SHARED_BY_SERVED_FRONTAGES',
                             'boundary':{'kind':'collection_frontages','name':'Mapped service streets and occupied parcels'},
                             'checks':{'whole_road_passes':True,'occupied_parcels_intact':True}})
        # Library and checkpoint identities use source pass order in every run.
        ordered = {g['id']:g for g in groups}
        return [ordered[g['id']] for g in self.groups], features, dict(memberships), children


def match_truck_ids(prior, revised):
    """Keep dispatch labels with the largest joint overlap in actually assigned addresses."""
    from ortools.graph.python import linear_sum_assignment
    for kind in {r['equipment'] for r in revised['routes']}:
        before = sorted((r for r in prior['routes'] if r['equipment']==kind),key=lambda r:r['id'])
        after = sorted((r for r in revised['routes'] if r['equipment']==kind),key=lambda r:r['id'])
        if len(before)!=len(after):
            raise ValueError('Street rebalancing changed the equipment fleet.')
        owner = {s['AddressId']:i for i,r in enumerate(before) for s in r['stops']}
        assignment = linear_sum_assignment.SimpleLinearSumAssignment()
        for j,route in enumerate(after):
            counts = Counter(owner[s['AddressId']] for s in route['stops'] if s['AddressId'] in owner)
            for i in range(len(before)):
                assignment.add_arc_with_cost(j,i,-counts[i])
        if assignment.solve()!=assignment.OPTIMAL:
            raise ValueError('Truck labels could not be matched to the previous dispatch sheet.')
        for j,route in enumerate(after):
            name = before[assignment.right_mate(j)]['id']
            route['id']=name
            for stop in route['stops']:stop['Truck']=name
            for f in route['geometry']['features']:f['properties']['route']=name
    revised['routes'].sort(key=lambda r:r['id'])


def connect_measured_frontages(partition, library, road, graph, links, portfolios):
    """Parcel footprints end at lot lines. Verify travel across intervening street space."""
    from partition_app.geography import FORWARD
    original=[set(row) for row in portfolios[0]]
    homes=defaultdict(list)
    for p in partition['points']:
        homes[p['section']].append((p['lon'],p['lat']))
    trees={}
    for area,points in homes.items():
        tree=STRtree(shapely.points(*FORWARD.transform(*zip(*points))))
        trees[area]=tree
    protected=STRtree(frontage_reference()[1])
    gaps={}
    def contact(a,b):
        key=tuple(sorted((a,b)))
        if key not in gaps:
            ta,tb=(trees[x] for x in key)
            indices,dist=tb.query_nearest(ta.geometries,all_matches=False,return_distance=True)
            pos=int(dist.argmin())
            x=ta.geometries[indices[0,pos]]
            y=tb.geometries[indices[1,pos]]
            known=any({a,b}<=cover for cover in original)
            gap=float(dist[pos])
            allowed=known or (gap<=230 and not len(protected.query(LineString([x,y]),predicate='intersects')))
            gaps[key]=(gap,allowed)
        return gaps[key]
    for cover in portfolios:
        for members in cover:
            connected={min(members)}
            pending=set(members)-connected
            while pending:
                touching=set.union(*(graph[a] for a in connected)) & pending
                if touching:
                    connected.update(touching)
                    pending-=touching
                    continue
                options=[(d,a,b) for a in sorted(connected) for b in sorted(pending)
                         for d,ok in [contact(a,b)] if ok]
                if not options:break
                gap,a,b=min(options)
                first=next(iter(library['sections'][a].values()))[0]
                second=next(iter(library['sections'][b].values()))[0]
                forward=road.route([first['end'],second['start']])
                reverse=road.route([second['end'],first['start']])
                graph[a].add(b);graph[b].add(a)
                links.append({'a':a,'b':b,'kind':'measured_frontage_connection','gap_m':round(gap,2),
                              'shared_boundary_m':0,'road_connection_m':round(min(forward['meters'],reverse['meters']),1),
                              'forward_m':round(forward['meters'],1),'reverse_m':round(reverse['meters'],1)})


def measured_operating_score(routes, cfg):
    from .settings import clock_seconds
    work=0
    for truck in routes:
        early=truck['early_seconds']/60
        after_target=max(0,clock_seconds(truck['return'])-clock_seconds(cfg['preferred_return']))/60
        work+=workload_penalty(truck['addresses_passed'],cfg['workload_target'][truck['equipment']],truck['equipment'])
        work+=early+early**2/60+after_target/3+after_target**2/50+truck['paid_seconds']/3600
    return work


def measured_score(result, metrics, cfg):
    return measured_operating_score(result['routes'],cfg)+sum(100*v['extra_drivers']+v['minority_addresses']+v['frontage_cut_weight']/2
                    +v['address_km_from_centre']+1.75*v['community_fragments']+3*v['outlying_piece_addresses']
                    for v in metrics.values())


def price_exchange(active, cfg, review, raw, incumbent, trial, price, *, curb_dividers=None):
    stream=cfg['streams'][0]
    groups,features,members,changes=review.prepare_exchange(trial)
    owner_by_id={i:g['section'] for g in groups for i in g['members']}
    old={s['AddressId']:r['id'] for r in incumbent['routes'] for s in r['stops']}
    old_members=defaultdict(set)
    for g in groups:
        old_members[old[g['members'][0]]].add(g['section'])
    original=[sorted(v) for v in old_members.values()]
    proposed=[sorted(v) for v in members.values()]
    part={**active,'areas':{'type':'FeatureCollection','features':features},
          'points':[{**p,'section':owner_by_id[p['id']]} for p in active['points']]}
    # Price the proposed cover. The original complete day is already measured
    # and retained independently, including all of its real loads and clocks.
    checkpoint={'settings':cfg,'partition':part,'groups':groups,'changes':incumbent['work_area_changes']+changes,
                  'memberships':{stream:proposed},'covers':{stream:[proposed]},'incumbent_cover':original,
                  'previous_library':raw,'frontage_assignments':incumbent.get('frontage_assignments',[]),
                  'street_exchange':True}
    if curb_dividers is not None:
        changed={t for group in review.groups for t in (review.owners[group['section']],trial.get(group['id']))
                 if group['id'] in trial and trial[group['id']]!=review.owners[group['section']]}
        checkpoint['cleanup_drivers']={frozenset(areas):truck for truck,areas in members.items()}
        checkpoint['fixed_trucks']={r['id']:r for r in incumbent['routes'] if r['id'] not in changed}
        checkpoint['curb_dividers']=curb_dividers
    return price(checkpoint)


def refine(active, cfg, cache, incumbent, progress, price):
    """Test measured pair exchanges and a joint offer across neighbours on one equipment fleet."""
    from .saved import saved_library
    from .roads import inventory
    if cfg.get('territory_policy')!='productive_blocks' or len(cfg['streams'])!=1 or len(incumbent['routes'])<2:
        return incumbent
    stream=cfg['streams'][0]
    raw,groups,anchors=saved_library(incumbent,cache)
    review=StreetReview(incumbent,groups,anchors,inventory(cache,progress)['roads'])
    original={g['id']:review.owners[g['section']] for g in groups}
    neighbourhoods=review.neighbours(original)

    def metrics(assignment):
        return {k:{**review.metrics(k,assignment),
                   **network.measures([assignment[g['id']] for g in network.graph.groups])}
                for k,network in neighbourhoods.items()}

    def limits(result):
        return (sum(abs(cfg[stream]['planned_loads']-r['load_count']) for r in result['routes']),
                sum(t['late_seconds'] for t in result['routes']))

    before=metrics(original)
    best=incumbent
    base_score=measured_score(incumbent,before,cfg)
    best_score=base_score
    trials=[]
    audit={'before':before,'after':before,'accepted':False,'pairs':[],'alternatives':trials,
           'incumbent_score':round(base_score,2),'measured_score':round(base_score,2)}

    def consider(name,trial):
        nonlocal best,best_score
        moved=sum(trial.get(g['id'],original[g['id']])!=original[g['id']] for g in groups)
        record={'alternative':name,'changed_passes':moved}
        trials.append(record)
        if not moved:
            return
        proposal_scores=metrics({**original,**trial})
        record['proposed']=proposal_scores
        if any(proposal_scores[k][m]>before[k][m] for k in before for m in ('extra_drivers','opposing_alley_handoffs')):
            record['reason']='More drivers on a continuous street or opposing sides of a marked alley.'
            return
        progress(None,'Pricing full truck days for '+name)
        try:
            result=price_exchange(active,cfg,review,raw,incumbent,trial,price)
        except (ValueError,RuntimeError) as exc:
            record['reason']=str(exc)
            return
        if (result['streams'][stream]['trucks_by_equipment']!=incumbent['streams'][stream]['trucks_by_equipment']
            or any(a>b for a,b in zip(limits(result),limits(incumbent)))):
            record['reason']='Real load counts, the latest return or the equipment fleet worsened.'
            return
        match_truck_ids(incumbent,result)
        owners={s['AddressId']:r['id'] for r in result['routes'] for s in r['stops']}
        final={g['id']:owners[g['members'][0]] for g in groups}
        actual=metrics(final)
        score=measured_score(result,actual,cfg)
        record.update(measured_score=round(score,2),returns=[r['return'] for r in result['routes']])
        if score>=best_score or any(actual[k][m]>before[k][m] for k in before for m in ('extra_drivers','opposing_alley_handoffs')):
            record['reason']='Measured operating and frontage scores retained the better completed plan.'
            return
        best=result
        best_score=score
        audit.update(accepted=True,after=actual,measured_score=round(score,2),selected=name)

    global_trial={}
    search={}
    releases=[]
    from .settings import clock_seconds
    preferred=clock_seconds(cfg['preferred_return'])
    clocks={r['id']:(round(r['yard_arrival_seconds']),max(1,round((r['pickup_seconds']+r['collection_drive_seconds']+
            r['collection_allowance_seconds'])/r['addresses_passed'])))
            for r in incumbent['routes']}
    for kind,network in neighbourhoods.items():
        progress(None,'Checking neighbouring '+kind+' territories across all drivers')
        moves,search[kind]=network.propose(cfg[stream]['daily_capacity'][kind]['maximum'],
                          cfg['workload_target'][kind],kind,cfg['fleet_solver_workers'],
                          max(12,min(60,cfg['fleet_search_seconds']/2)),clocks,preferred)
        global_trial.update(moves)
        pieces=network.remote_pieces(clocks,preferred)
        if pieces:
            rank,owner,units=pieces[0]
            releases.append((rank,kind,owner,units))
    audit['neighbour_search']=search
    consider('joint neighbouring territories',global_trial)
    if releases:
        _,kind,owner,units=max(releases)
        network=neighbourhoods[kind]
        release_size=sum(network.size[u] for u in units)
        progress(None,f'Testing a connected transfer of {release_size} detached addresses from {owner}')
        transfers,status=network.propose(cfg[stream]['daily_capacity'][kind]['maximum'],
                    cfg['workload_target'][kind],kind,cfg['fleet_solver_workers'],
                    max(12,min(60,cfg['fleet_search_seconds']/2)),clocks,preferred,(owner,units))
        audit['remote_transfer']={'owner':owner,'addresses':release_size,'status':status}
        if transfers:
            keep={i:o for i,o in global_trial.items() if i not in network.graph.index}
            consider('connected transfer from a late truck',{**keep,**transfers})
    trial,audit['pairs']=review.choose(cfg,stream,progress)
    consider('paired street exchanges',trial)
    best['street_ownership_review']=audit
    return best
