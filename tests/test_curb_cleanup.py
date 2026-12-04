from types import SimpleNamespace

import pytest
import shapely
from shapely.geometry import LineString

from partition_app.geography import REVERSE
from routing_app import curb_cleanup as cleanup


def test_opposite_banks_use_only_supported_length(monkeypatch):
    x, y = 630000, 5520000
    line = LineString([(x, y), (x + 900, y)])
    _, left, valid = cleanup.banks(line, shapely.points(
        [(x - 8, y + 10), (x + 55, y + 20), (x + 55, y - 20), (x + 950, y - 20)]))
    assert left.tolist()[1:3] == [True, False]
    assert valid.tolist() == [False, True, True, False]
    monkeypatch.setattr(cleanup, 'finite_dividers', lambda roads: [('example ave', line)])
    anchors = {}
    owners = {}
    for j in range(40):
        for side, truck in [(1, 'A'), (-1, 'B')]:
            i = str(j) + truck
            anchors[i] = {'original': REVERSE.transform(x + 20 + 16*j, y + side*20)}
            owners[i] = 'B' if i == '10A' else truck
    anchors['end'] = {'original': REVERSE.transform(x - 20, y - 22)}
    owners['end'] = 'A'
    review = SimpleNamespace(anchors=anchors, groups=[{'id': i, 'members': [i]} for i in anchors],
                             road_by_id={}, trucks={t: {'equipment': 'ASL'} for t in 'AB'})
    offer, = cleanup.corridor_offers(review, owners)
    assert offer['targets'] == {'10A': 'A'}
    assert cleanup.corridor_offers(review, {**owners, '10A': 'A'}) == []
    review.trucks['B']['equipment'] = 'RL'
    assert cleanup.corridor_offers(review, owners) == []


def crossing():
    # Two directed curbs on the same road. The first truck originally does both.
    groups=[{'id': i, 'section': t, 'members': [i], 'frontage_block': edge}
            for i,t,edge in [('a','A','road'),('b','A','road'),('c','B','elsewhere')]]
    anchors={i: {'original': REVERSE.transform(630000+side*20,5520000),
                 'coordinate':REVERSE.transform(630000,5520000),'bearing':bearing, 'source_access':'curbside',
                 'road_name': 'Garden St', 'road_id':'edge', 'review':[]}
             for i,side,bearing in [('a',1,5),('b',-1,185),('c',3,5)]}
    street=SimpleNamespace(groups=groups, owners={'A':'A','B':'B'}, anchors=anchors, parcels={},
        trucks={t:{'equipment':'ASL'} for t in 'AB'}, alley_peers={}, road_by_id={'edge':{'tags':{}}},
        result={'validation':{'garbage':{}}})
    return street


def test_divider_may_separate_two_verified_curbs_but_never_a_lane_property_or_same_curb():
    street=crossing()
    review=cleanup.CleanupReview(street)
    move={'b':'B'}
    with pytest.raises(ValueError,match='away from'):
        review.check(move,set())
    groups,proofs=review.check(move,{'garden st'})
    assert groups==move and proofs[0]['banks']==[['a'],['b']]
    street.anchors['b']['bearing']=9
    with pytest.raises(ValueError,match='same curb'):
        review.check(move,{'garden st'})
    street.anchors['b']['bearing']=185
    original=street.anchors['b']['original']
    street.anchors['b']['original']=street.anchors['c']['original']
    with pytest.raises(ValueError,match='distinct banks'):
        review.check(move,{'garden st'})
    street.anchors['b']['original']=original
    street.road_by_id['edge']['tags']={'service':'alley'}
    with pytest.raises(ValueError,match='rear lane'):
        review.check(move,{'garden st'})
    street.road_by_id['edge']['tags']={}
    street.alley_peers={'ASL':{('a','b')}}
    with pytest.raises(ValueError,match='opposite banks'):
        review.check(move,{'garden st'})
    street.alley_peers={}
    street.parcels={'a':'parcel','b':'parcel'}
    with pytest.raises(ValueError,match='occupied property'):
        cleanup.CleanupReview(street).check(move,{'garden st'})


def test_post_replay_proof_names_exact_collecting_rows_and_equipment():
    split={'equipment':'ASL','block':'1','trucks':['A','B']}
    unrelated={**split,'block':'2'}
    validation={'shared_collection_blocks':[split,unrelated]}
    routes=[{'id':'A','equipment':'ASL','stops':[{'AddressId':'a'}]},
            {'id':'B','equipment':'ASL','stops':[{'AddressId':'b'}]}]
    anchors={i:{'road_id':'edge'} for i in 'ab'}
    proof={'equipment':'ASL','block':'1','road':'road st','banks':[['a'],['b']]}
    cleanup.check_divider_banks(validation,routes,anchors,{'edge':'1'},[proof])
    assert validation['shared_collection_blocks']==[unrelated]
    assert validation['road_divider_blocks']==[{**proof,'trucks':['A','B']}]
    for changed in ({**proof,'equipment':'RL'},{**proof,'banks':[['a'],['b','extra']]}):
        validation={'shared_collection_blocks':[split]}
        cleanup.check_divider_banks(validation,routes,anchors,{'edge':'1'},[changed])
        assert validation['road_divider_blocks']==[]
        assert validation['shared_collection_blocks']==[split]


def test_soft_target_can_be_exceeded_but_hard_capacity_still_applies():
    cfg={'garbage':{'daily_capacity':{'ASL':{'maximum':1370}}},'workload_target':{'ASL':1300}}
    check=SimpleNamespace(driver={str(i):'A' if i<10 else 'B' for i in range(1379)},
                          street=SimpleNamespace(trucks={t:{'equipment':'ASL'} for t in 'AB'}))
    cleanup.size_check(check,{'0':'B'},cfg)
    with pytest.raises(ValueError,match='1371'):
        cleanup.size_check(check,{'0':'B','1':'B'},cfg)


def test_detached_property_needs_one_surrounding_owner_and_two_real_contacts():
    groups=[{'id':i,'count':n,'members':[i],'road_name':'Local St'} for i,n in [('a',1),('b',8),('c',5),('d',9)]]
    graph=SimpleNamespace(groups=groups)
    near={0:{1,2},1:{0,2},2:{0,1},3:set()}
    owners={'a':'A','b':'B','c':'B','d':'A'}
    offer,=cleanup.isolated_sites(graph,owners,near)
    assert offer['targets']=={'a':'B'}
    assert not cleanup.isolated_sites(graph,{**owners,'c':'C'},near)
    near[3].add(0)
    near[0].add(3)
    assert not cleanup.isolated_sites(graph,owners,near)


def test_automatic_move_needs_real_connection_to_the_recipient():
    review=object.__new__(cleanup.CleanupReview)
    groups=[{'id':i,'road_name':'Local St'} for i in 'abcd']
    graph=SimpleNamespace(groups=groups,near=[(0,1,15),(1,2,1),(2,3,15)],runs=['x','x','y','z'])
    review.street=SimpleNamespace(graphs={'ASL':graph})
    review.owners={'a':'A','b':'A','c':'B','d':'B'}
    assert not review.connected({'a':'B','b':'B'})
    graph.near[1]=(1,2,10)
    assert review.connected({'a':'B','b':'B'})
    assert not review.protects_other_runs({'a':'B'},set())
    assert review.protects_other_runs({'a':'B','b':'B'},set())
