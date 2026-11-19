from types import SimpleNamespace
import pytest

from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union

from partition_app.enclosures import consolidate as consolidate_sites,divider_status


def consolidate(regions):
    points=[Point(0,0)] * (max(i for r in regions for i in r['members'])+1)
    for r in regions:
        for i in r['members']:points[i]=r['geometry'].representative_point()
    return consolidate_sites(regions,points,SimpleNamespace(nearby_features=lambda geometry,categories:[]))


def region(geometry,members):
    return {'geometry':geometry,'members':set(members),'parents':set(),'links':[],'boundaries':[]}


def test_enclosed_serviced_site_joins_surrounding_area_without_an_invented_path():
    outside=box(0,0,100,100);site=box(35,35,45,45)
    before=[region(outside.difference(site),range(1,12)),region(site,{0})]
    result,audit=consolidate(before)
    assert len(result)==1 and result[0]['geometry'].equals(outside)
    assert result[0]['members']==set(range(12))
    assert audit[0]['shared_boundary_fraction']==1
    assert before[0]['members']==set(range(1,12))
    assert before[0]['geometry'].interiors
    assert consolidate(result)[1]==[]


def test_almost_surrounded_site_selects_the_dominant_owner_and_preserves_other_land():
    site=box(40,40,60,60)
    small_neighbour=box(60,40,80,50)
    host=box(0,0,100,100).difference(site).difference(small_neighbour)
    before=[region(site,{0,1}),region(host,range(2,30)),region(small_neighbour,range(30,130))]
    result,audit=consolidate(before)
    assert len(audit)==1 and audit[0]['shared_boundary_fraction']==.875
    assert any(r['geometry'].equals(host.union(site)) and len(r['members'])==30 for r in result)
    assert any(r['geometry'].equals(small_neighbour) and r['members']==set(range(30,130)) for r in result)
    assert unary_union([r['geometry'] for r in result]).equals(unary_union([r['geometry'] for r in before]))
    assert result[0]['geometry'].intersection(result[1]['geometry']).area==0


def test_shared_edge_or_two_surrounding_owners_are_not_enclosure():
    adjacent=[region(box(0,0,10,10),{0}),region(box(10,0,100,10),range(1,20))]
    assert consolidate(adjacent)[1]==[]
    site=box(40,40,60,60)
    split=[region(site,{0}),region(box(0,0,50,100).difference(site),range(1,20)),
           region(box(50,0,100,100).difference(site),range(20,40))]
    assert consolidate(split)[1]==[]


def test_full_neighbourhood_and_disconnected_sites_do_not_receive_pocket_exception():
    site=box(40,40,60,60);outside=box(0,0,100,100)
    big=[region(site,range(100)),region(outside.difference(site),range(100,300))]
    assert consolidate(big)[1]==[]
    detached=[region(box(40,40,50,50).union(box(200,200,210,210)),{0,1}),
              region(outside.difference(box(40,40,50,50)),range(2,30))]
    assert consolidate(detached)[1]==[]


def test_recorded_site_exception_does_not_waive_rail_separation_between_other_populations():
    rail={'id':'rail','category':'railway','geometry':LineString([(50,-5),(50,105)])}
    geography=SimpleNamespace(nearby_features=lambda geometry,categories:[rail] if 'railway' in categories else [])
    points=[Point(25,25),Point(75,25),Point(80,30)]
    area={'surrounded_pockets':[{'members':[0],'shared_boundary_fraction':1}]}
    allowed=divider_status(box(0,0,100,100),{0,1,2},area,points,geography,{'railway'})
    assert allowed=={'blocked':False,'surrounded_pocket_exception':True}
    points[2]=Point(20,30)
    rejected=divider_status(box(0,0,100,100),{0,1,2},area,points,geography,{'railway'})
    assert rejected=={'blocked':True,'surrounded_pocket_exception':False}
    assert divider_status(box(0,0,100,100),{0,1},{},points,geography,{'railway'})['blocked']


@pytest.mark.parametrize('count,merged',[(9,True),(10,False),(99,False)])
def test_operator_threshold_is_strictly_fewer_than_ten_addresses(count,merged):
    outside=box(0,0,100,100);site=box(20,20,30,30)
    regions=[region(site,range(count)),region(outside.difference(site),range(count,count+100))]
    result,changes=consolidate(regions)
    assert bool(changes) is merged
    assert len(result)==(1 if merged else 2)


@pytest.mark.parametrize('category,merged',[('railway',True),('waterway',False),('controlled_road',False),('high_speed_road',False),('water_area',False)])
def test_tiny_site_railway_exception_does_not_erase_water_or_highway_barriers(category,merged):
    outside=box(0,0,100,100);site=box(20,20,30,30)
    feature={'id':'physical-divider','category':category,
             'geometry':box(48,-5,52,105) if category=='water_area' else LineString([(50,-5),(50,105)])}
    geography=SimpleNamespace(nearby_features=lambda geometry,categories:[feature] if category in categories else [])
    points=[Point(25,25),Point(75,25),Point(80,30)]
    result,changes=consolidate_sites([region(site,{0}),region(outside.difference(site),{1,2})],points,geography)
    assert bool(changes) is merged
    assert len(result)==(1 if merged else 2)


def test_recorded_small_sites_cannot_accumulate_into_an_exempt_community():
    rail={'id':'physical-divider','category':'railway','geometry':LineString([(50,-5),(50,105)])}
    geography=SimpleNamespace(nearby_features=lambda geometry,categories:[rail] if 'railway' in categories else [])
    points=[Point(25,25)]*10+[Point(75,25)]*100
    recorded={'surrounded_pockets':[{'members':list(range(5)),'shared_boundary_fraction':1},
                                    {'members':list(range(5,10)),'shared_boundary_fraction':1}]}
    assert divider_status(box(0,0,100,100),set(range(110)),recorded,points,geography,{'railway'})['blocked']
