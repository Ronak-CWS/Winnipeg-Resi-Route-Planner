from collections import Counter

from routing_app.optimizer import fleet_cover
from routing_app.settings import settings
from routing_app.territory import assign_frontages, avoid_subdivisions, residential_blocks
from routing_app.workload import connected_capacity_cover


def test_capacity_floor_seed_uses_whole_connected_sections_and_gross_limits():
    graph={'A':{'B'},'B':{'A','C'},'C':{'B','D'},'D':{'C'}}
    counts={'A':700,'B':640,'C':590,'D':730}
    groups=connected_capacity_cover(graph,counts,1370)
    assert set(groups)=={frozenset('AB'),frozenset('CD')}
    graph['A'].clear();graph['B'].remove('A')
    assert connected_capacity_cover(graph,counts,1370)==[]


def test_measured_portfolio_without_singletons_requires_every_service_section():
    from routing_app.optimizer import measured_cover_hint
    candidates=[{'sections':['A','B']},{'sections':['C','D']}]
    groups=[[['A','B'],['C','D']]]
    assert measured_cover_hint(candidates,[(1,),(1,)],None,groups,'ABCD')==[0,1]
    assert measured_cover_hint(candidates,[(1,),(1,)],None,groups,'ABCDE') is None


def test_saved_subdivision_can_resume_only_on_identical_pickups_and_mapped_passes():
    from copy import deepcopy
    import pytest
    from routing_app.saved import restore_work_areas
    cfg=settings()
    source={'key':'a','partition_hash':'b','points':[{'id':'1','lat':49.8,'pickup_type':'ASL','section':'A'}]}
    group={'id':'pass','section':'A','parent_section':'A','road_id':'road','direction':1,'members':['1']}
    part=deepcopy(source)
    part['points'][0]['section']='A-West'
    part['areas']={'features':[{'id':'A-West','properties':{'pickup_type':'ASL'}}]}
    saved={'settings':cfg,'partition':part,'groups':[{**group,'section':'A-West'}],'changes':[]}
    assert restore_work_areas(source,[group],saved,cfg)[1][0]['section']=='A-West'
    for field,value in [('lat',50),('pickup_type','RL')]:
        different=deepcopy(saved);different['partition']['points'][0][field]=value
        with pytest.raises(ValueError):restore_work_areas(source,[group],different,cfg)
    for field,value in [('direction',-1),('members',['other'])]:
        different=deepcopy(saved);different['groups'][0][field]=value
        with pytest.raises(ValueError):restore_work_areas(source,[group],different,cfg)
    with pytest.raises(ValueError):restore_work_areas(source,[group],saved,{**cfg,'crew_start':'07:00'})


def test_dispatch_hold_keeps_the_intake_id_and_excludes_both_streams(tmp_path, monkeypatch):
    from partition_app.inputs import parse_upload
    from routing_app import engine
    upload = (b'AddressId,CombinedAddress,CollectionDay,PickupType,Latitude,Longitude,PickupHoldReason\n'
              b'101,10 Example St,Friday,ASL,49.85,-97.15,Confirm safe access\n'
              b'102,12 Example St,Friday,ASL,49.85,-97.151,\n')
    ds = parse_upload(upload, 'Friday.csv')
    part = {'partition_hash':'source', 'points':[{**row,'section':'FRI-002'} for row in ds.rows]}
    def calculate(active,cfg,*args):
        assert [p['id'] for p in active['points']]==['102'] and active['partition_hash']!='source'
        return {'partition_hash':active['partition_hash'],
                'validation':{s:{'exactly_once':True} for s in cfg['streams']},
                'routes':[{'stream':s,'stops':[{'AddressId':'102'}]} for s in cfg['streams']]}
    monkeypatch.setattr(engine,'_run',calculate)
    result=engine.run(part,settings({'local_solver_workers':1}),tmp_path)
    assert result['partition_hash']=='source' and len(part['points'])==2
    assert result['pending_pickups']==[{'AddressId':'101','Address':'10 Example St','PickupType':'ASL',
                                         'Latitude':49.85,'Longitude':-97.15,'Section':'FRI-002','Reason':'Confirm safe access'}]
    assert result['status']=='PICKUP_ACCESS_PENDING' and not result['fleet_recommendation_supported']
    assert all(v['all_intake_accounted'] and v['routed_exactly_once'] and not v['exactly_once'] for v in result['validation'].values())


def road(ident, coords, **tags):
    return dict(id=ident, name='Example Road', coords=coords,
                tags={'highway':'residential','oneway':'yes',**tags})


def test_only_opposing_carriageways_on_the_same_local_block_share_an_owner():
    a=(-97.2,49.8)
    b=(-97.2,49.802)
    roads=[road('a',[a,b]),road('b',[(-97.20018,49.802),(-97.20018,49.8)]),
           road('next',[b,(-97.2,49.804)]),road('distant',[(-97.3,49.802),(-97.3,49.8)]),
           road('major',[a,b],highway='secondary',maxspeed='60')]
    blocks=residential_blocks([{'road_id':r['id']} for r in roads],roads)
    assert blocks=={'a':'a','b':'a','next':'next','distant':'distant'}


def test_handoff_preserves_original_parent_and_equipment_and_checks_headroom():
    def plan(limit):
        groups=[]
        points=[]
        for section,edge,n in [('A','a',3),('B','b',2),('B','c',2),('R','a',2)]:
            members=[f'{section}{edge}{i}' for i in range(n)]
            groups.append(dict(section=section,parent_section=section,road_id=edge,road_name='A road',count=n,members=members))
            points.extend(dict(id=i,section=section) for i in members)
        partition={'points':points,'areas':{'features':[dict(id=s,properties={'pickup_type':'RL' if s=='R' else 'ASL'}) for s in ['A','B','R']]}}
        audit=assign_frontages(partition,groups,{'a':'a','b':'a','c':'c'},{'ASL':limit,'RL':4})
        return audit,groups,partition
    audit,passes,part=plan(6)
    assert len(audit)==1 and audit[0]['owner']=='A'
    assert [p['section'] for p in passes]==['A','A','B','R']
    assert [p['parent_section'] for p in passes]==['A','B','B','R']
    assert Counter(p['section'] for p in part['points'])=={'A':5,'B':2,'R':2}
    audit,passes,_=plan(4)
    assert 'constraint' in audit[0] and passes[1]['section']=='B'


def test_same_size_early_community_plan_beats_on_time_scattered_plan():
    def choice(sections,communities,gap,early):
        return dict(sections=list(sections),community_count=communities,collection_gap_m=gap,
                    added_collection_spread=gap*2,plan=dict(early_seconds=early,late_seconds=0,
                    seconds=30000-early,paid_seconds=30000-early,overtime_seconds=0))
    options=[choice('AB',1,0,600),choice('CD',1,0,0),
             choice('AC',2,1500,0),choice('BD',2,1500,0)]
    assert settings()['territory_policy']=='productive_blocks'
    local,_=fleet_cover(list('ABCD'),options,3,community_first=True)
    clock,_=fleet_cover(list('ABCD'),options,3,community_first=False)
    assert local==options[:2] and clock==options[2:]


def test_productive_routes_merge_small_neighbouring_territories_even_when_a_parent_is_shared():
    def route(s, addresses, communities, early=0):
        from routing_app.optimizer import workload_penalty
        return dict(sections=list(s),community_count=communities,plan=dict(
            early_seconds=early,late_seconds=0,overtime_seconds=0,seconds=25000,
            addresses_passed=addresses,workload_penalty=workload_penalty(addresses,1300,'ASL')))
    options=[route('A',900,1),route('B',400,1),route('C',900,1),route('D',400,1),
             route('AB',1300,2,600),route('CD',1300,2,300)]
    chosen,_=fleet_cover(list('ABCD'),options,3,productive=True)
    assert chosen==options[-2:]


def test_productive_workload_uses_gross_addresses_and_a_steep_upper_band():
    from routing_app.optimizer import workload_penalty
    cost=lambda n:workload_penalty(n,1300,'ASL')
    assert cost(1300)==0 and cost(1340)>cost(1320)
    assert cost(1360)-cost(1340)>10*(cost(1340)-cost(1320))
    assert cost(1370)>cost(1360) and cost(400)>cost(900)>cost(1200)


def test_productive_fleet_can_trade_two_whole_pieces_to_remove_pockets():
    from routing_app.boundary_affinity import TerritoryContact
    from routing_app.optimizer import PRODUCTIVE_OBJECTIVES, fleet_costs, improve_measured_pairs
    parents={'a':'west','x':'west','b':'east','y':'east'}
    links=[dict(a=a,b=b,shared_boundary_m=length)
           for a,b,length in [('a','x',850),('b','y',530),('a','y',32),('b','x',0)]]
    contact=TerritoryContact(links,parents)
    graph={a:{edge['b'] if edge['a']==a else edge['a'] for edge in links
              if a in (edge['a'],edge['b'])} for a in parents}
    counts={'a':1128,'b':1148,'x':74,'y':134}
    def day(areas,price):
        return {'sections':list(areas),'pickup_type':'ASL',
                'weakly_attached_areas':list(contact.pockets(frozenset(areas))),
                'plan':{'paid_seconds':28000,'seconds':28000,'overtime_seconds':0,'late_seconds':0,
                        'early_seconds':3600,'addresses_passed':sum(counts[s] for s in areas),'workload_penalty':price}}
    choices=[day('ay',15),day('bx',61),day('ax',97),day('by',4)]
    proposals=contact.exchanges(choices[:2],graph,counts,{'ASL':1370})
    assert {frozenset('ax'),frozenset('by')}<=proposals
    assert not contact.exchanges(choices[:2],graph,counts,{'ASL':1200})
    scores=[tuple(fleet_costs(c,parents)[k] for k in PRODUCTIVE_OBJECTIVES) for c in choices]
    assert improve_measured_pairs(choices,scores,[0,1])==[2,3]
    assert fleet_cover(list(parents),choices,2,productive=True,parent_sections=parents)[0]==choices[2:]
    # Existing priorities still win if reuniting would breach the latest yard return.
    choices[2]['plan']['late_seconds']=600
    assert fleet_cover(list(parents),choices,2,productive=True,parent_sections=parents)[0]==choices[:2]


def test_contact_ignores_gap_links_and_mapped_major_dividers():
    from routing_app.boundary_affinity import TerritoryContact
    parents={a:a for a in 'abcd'}
    links=[dict(a='a',b=b,shared_boundary_m=n) for b,n in [('b',0),('c',240),('d',800)]]
    major=[dict(sections=['a','d'],major_m=800,shared_m=800)]
    split=[dict(parent='parent',children=['a','c'],boundary={'kind':'railway'})]
    contact=TerritoryContact(links,parents,major,split)
    assert contact.pockets(frozenset('ab'))==()
    assert contact.pockets(frozenset('a'))==()
    assert TerritoryContact(links,parents).pockets(frozenset('ab'))==('a',)


def test_timed_out_fleet_search_keeps_measured_adjacent_trucks_and_continues(monkeypatch):
    from ortools.sat.python import cp_model
    def route(sections, communities, gap=0, seconds=24000):
        return dict(sections=list(sections), community_count=communities, collection_gap_m=gap,
                    plan=dict(late_seconds=0, seconds=seconds, overtime_seconds=0))
    singles = [route(s,1) for s in 'ABCD']
    local = [route('AB',1), route('CD',1)]
    worse = [route('BA',1,seconds=26000), route('AC',2,1400), route('BD',2,900)]
    solve = cp_model.CpSolver.Solve
    def timeout(solver, model):
        solve(solver, cp_model.CpModel())
        return cp_model.UNKNOWN
    monkeypatch.setattr(cp_model.CpSolver,'Solve',timeout)
    phases=[]
    selected,_=fleet_cover(list('ABCD'),singles+worse+local,2,community_first=True,metrics=phases)
    assert selected==local
    assert {'community_owners','trucks','paid_time'} <= {phase['stage'] for phase in phases}


def test_try_whole_shared_block_before_subdividing_an_over_capacity_section():
    groups=[]
    points=[]
    for section,edge,n in [('A','shared',2),('A','interior',9),('B','shared',3),
                           ('B','nearby',2),('isolated','distant',12)]:
        ids=[f'{section}{edge}{i}' for i in range(n)]
        groups.append(dict(section=section,parent_section=section,road_id=edge,road_name=edge,count=n,members=ids))
        points.extend(dict(id=i,section=section) for i in ids)
    part={'points':points,'areas':{'features':[dict(id=s,properties={'pickup_type':'RL'}) for s in ('A','B','isolated')]}}
    audit=avoid_subdivisions(part,groups,{'shared':'shared'},{'RL':10},{})
    assert [(a['owner'],a['stage']) for a in audit]==[('B','before_subdivision')]
    assert Counter(p['section'] for p in points)=={'A':9,'B':7,'isolated':12}
    assert len(part['areas']['features'])==3 and groups[0]['parent_section']=='A'


def test_required_division_can_follow_a_street_while_one_truck_keeps_both_curbs():
    from types import SimpleNamespace
    from shapely.geometry import LineString, Point, box, mapping
    from shapely.strtree import STRtree
    from partition_app.geography import unproject
    from routing_app.work_areas import best_split
    parent=box(600000,5500000,600400,5500400)
    line=LineString([(600200,5499990),(600200,5500410)])
    geo=SimpleNamespace(roads=[],base_roads=[dict(id='road',name='Example',type='ROAD',geometry=line)],
                        parcels=[],parcel_tree=STRtree([]),nearby_features=lambda *a:[])
    feature={'geometry':mapping(unproject(parent)),'properties':{'pickup_type':'ASL'}}
    anchors={}
    groups=[]
    for label,n,x,road in [('west',100,600080,'west'),('east',100,600320,'east'),
                           ('left',12,600185,'middle'),('right',10,600215,'middle')]:
        members=[]
        for i in range(n):
            ident=f'{label}-{i}'
            p=unproject(Point(x,5500020+i*3))
            anchors[ident]={'original':[p.x,p.y]}
            members.append(ident)
        groups.append(dict(members=members,count=n,road_id=road,road_name=road))
    blocks={'middle':'middle'}
    assert best_split(feature,groups,anchors,geo,blocks=blocks)[0] is None
    chosen,_=best_split(feature,groups,anchors,geo,blocks=blocks,max_addresses=130)
    assert sorted(chosen['sizes'].values())==[100,122]
    assert chosen['owners']['left-0']==chosen['owners']['right-0']
    assert chosen['frontage_moves']==10
    assert best_split(feature,groups,anchors,geo,blocks=blocks,max_addresses=115)[0] is None
