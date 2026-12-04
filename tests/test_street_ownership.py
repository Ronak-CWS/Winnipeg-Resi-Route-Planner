from collections import Counter

from routing_app.street_ownership import FrontageExchange, StreetOwnership, street_runs


def test_finite_frontages_continue_at_local_junctions_and_end_at_large_cross_streets():
    def edge(ident, name, a, b, classification='residential'):
        return {'id':ident, 'name':name, 'nodes':[a,b], 'tags':{'highway':classification}}
    roads = [edge('a','Garden Street',0,1),edge('b','Garden St',1,2),edge('c','Garden St',2,3),
             edge('d','Garden St',9,10),edge('lane','Short Place',1,11),
             edge('avenue','Cross Avenue',2,12,'secondary'),edge('avenue2','Cross Avenue',2,13,'secondary'),
             edge('spur','Collector Spur',1,31,'tertiary'),edge('bridge','Overpass',20,21,'primary')]
    runs=street_runs(roads)
    assert runs['a']==runs['b']
    assert len({runs['a'],runs['c'],runs['d']})==3
    groups=[{'section':area,'street_run':runs[road],'count':n} for area,road,n in
            [('A','a',2),('B','b',50),('C','c',20),('D','d',5),('R','a',7)]]
    geography=StreetOwnership(groups,{'A':'ASL','B':'ASL','C':'ASL','D':'ASL','R':'RL'})
    assert geography.cost(frozenset('AB'))==0
    assert geography.cost(frozenset('A'))+geography.cost(frozenset('B'))>0
    assert geography.cost(frozenset('CDR'))==0


def test_connected_reciprocal_exchange_can_give_one_driver_an_entire_interior_street():
    groups=[];anchors={};owners=[]
    for i,(run,owner) in enumerate([('a','T1'),('b','T1'),('c','T2'),('c','T1'),('d','T2'),('e','T2')]):
        ids=[f'{i}-{j}' for j in range(2)]
        for j,ident in enumerate(ids):
            anchors[ident]={'original':[-97.18+i*.0005,49.86+j*.00004]}
        groups.append({'id':str(i),'road_id':str(i),'street_run':run,'members':ids,'count':2})
        owners.append(owner)
    graph=FrontageExchange(groups,anchors,[])
    proposals=graph.proposals(owners,('T1','T2'),8,6,'ASL',2)
    assert proposals
    for opt in proposals:
        assert opt['2']==opt['3']
        assert max(Counter(opt.values()).values())*2<=8
        assert set(opt)=={g['id'] for g in groups}


def test_strong_crossing_alone_does_not_reward_a_truck_handoff():
    from routing_app.optimizer import fleet_costs
    config={'sections':['a'],'plan':{'late_seconds':0,'seconds':28800,'overtime_seconds':0}}
    clear=fleet_costs(config,{'a':'a'})
    split=fleet_costs({**config,'street_handoff_cost':90},{'a':'a'})
    assert split['productive_cost']-clear['productive_cost']==90
    for k in ('required_loads','late','trucks'):
        assert split[k]==clear[k]


def test_capacity_neutral_three_driver_exchange_removes_interior_pockets():
    from types import SimpleNamespace
    import numpy as np
    from routing_app.neighbour_exchange import NeighbourExchange
    original=list('ABABCB CAC'.replace(' ',''))
    graph=SimpleNamespace(groups=[{'id':str(i)} for i in range(9)], site=[{i} for i in range(9)],
                          runs=list(range(1,10)), weights=np.ones(9,dtype=int)*2,
                          xy=np.array([(i*75,0) for i in range(9)]),
                          near=[(i,i+1,20) for i in range(8)])
    neighbourhoods=[Counter({str(i//3):2}) for i in range(9)]
    search=NeighbourExchange(graph,original,neighbourhoods)
    moves,status=search.propose(6,6,'ASL',1,3)
    assert status=='OPTIMAL' and moves
    final=[moves.get(str(i),owner) for i,owner in enumerate(original)]
    assert Counter(final)==Counter(original) and all(len(set(final[i:i+3]))==1 for i in (0,3,6))
    assert search.measures(final)['separate_pieces']==0<search.measures(original)['separate_pieces']


def test_no_transfer_to_a_nearer_truck_across_a_physical_separator():
    from types import SimpleNamespace
    import numpy as np
    from routing_app.neighbour_exchange import NeighbourExchange
    graph=SimpleNamespace(groups=[{'id':str(i)} for i in range(3)],site=[{i} for i in range(3)],
                          runs=[None]*3,weights=np.array([2,2,2]),xy=np.array([(0,0),(800,0),(810,0)]),
                          near=[(0,1,15),(1,2,1)])
    review=NeighbourExchange(graph,['A','A','B'],[Counter() for _ in range(3)])
    assert review.propose(6,4,'ASL',1,2)[0]=={}


def test_frontage_parcels_are_connected_using_verified_road_travel(monkeypatch):
    from routing_app import frontage_refinement
    from shapely.geometry import LineString
    from shapely.strtree import STRtree
    from partition_app.geography import project
    from types import SimpleNamespace
    # The eastern pair lies across a waterway in separate original territories.
    barrier=project(LineString([(-97.1803,49.84),(-97.1803,49.87)]))
    monkeypatch.setattr(frontage_refinement,'frontage_reference',lambda:(None,[barrier],STRtree([])))
    pts=[{'section':s,'lon':x,'lat':49.86} for s,x in [('a',-97.182),('b',-97.181),('c',-97.18)]]
    library={'sections':{s:{'garbage':[{'start':s,'end':s}]} for s in 'abc'}}
    graph={s:set() for s in 'abc'}
    links=[]
    road=SimpleNamespace(route=lambda ends:{'meters':185 if ends==['a','b'] else 210})
    frontage_refinement.connect_measured_frontages({'points':pts},library,road,graph,links,
                                                  [[['a','b'],['c']],[['a'],['b','c']]])
    assert graph=={'a':{'b'},'b':{'a'},'c':set()}
    assert len(links)==1 and links[0]['shared_boundary_m']==0
    assert (links[0]['forward_m'],links[0]['reverse_m'])==(185,210)
