from types import SimpleNamespace
import pytest
from shapely.geometry import Point,LineString,box
from shapely.strtree import STRtree
from partition_app.road_candidates import chains,complete,natural_edge_completions
from partition_app.geography import subdivide


def test_multi_road_candidates_follow_the_complete_mapped_chain():
    lines=[LineString([(0,500),(300,500)]),LineString([(300,500),(300,700)]),
        LineString([(300,700),(1000,700)])]
    roads=[{'id':str(i),'name':f'Road {i}','geometry':line} for i,line in enumerate(lines)]
    geo=SimpleNamespace(roads=roads,base_roads=roads)
    candidates=chains(box(0,0,1000,1000),geo)
    assert candidates and any(len(c['road_ids'])==3 for c in candidates)
    assert all(c['geometry'].difference(lines[0].union(lines[1]).union(lines[2])).is_empty for c in candidates)


def test_endpoint_gap_completion_stays_in_mapped_road_space_outside_parcels():
    mapped=LineString([(0,50),(100,50)]);candidate=LineString([(.1,50),(100,50)])
    geo=SimpleNamespace(roads=[{'geometry':mapped}],road_tree=STRtree([mapped]),parcels=[],parcel_tree=STRtree([]))
    completed=complete(candidate,box(0,0,100,100),geo)
    assert completed.distance(Point(0,50))<1e-9
    parcel=box(.02,49,.08,51);geo.parcels=[{'geometry':parcel}];geo.parcel_tree=STRtree([parcel])
    assert complete(candidate,box(0,0,100,100),geo).distance(Point(0,50))==.1


def gap_geography(*,water=True,junction=True,obstruction=False,flanks=True):
    road={'id':'approach','name':'Approach','road_ids':['approach'],
          'geometry':LineString([(-10,100),(200,100)])}
    roads=[road]+([{'id':'crossing','name':'Crossing','geometry':LineString([(200,0),(200,200)])}] if junction else [])
    parcels=([{'id':'north','geometry':box(215,103,315,180)},
              {'id':'south','geometry':box(215,20,315,97)}] if flanks else [])
    if obstruction:parcels.append({'id':'obstructed','geometry':box(325,95,335,105)})
    features=[{'id':'river','category':'waterway','geometry':LineString([(400,-10),(400,210)])}] if water else []
    geography=SimpleNamespace(roads=roads,base_roads=roads,parcels=parcels,
        parcel_tree=STRtree([p['geometry'] for p in parcels]),
        nearby_features=lambda g,c:[f for f in features if f['category'] in c and g.intersects(f['geometry'])])
    return geography,road


def test_parcel_corroborated_continuation_generates_a_finite_boundary_not_a_road():
    geography,road=gap_geography();parent=box(0,0,400,200)
    assert len(subdivide(parent,[road['geometry']]))==1
    candidates=natural_edge_completions(parent,geography,[road])
    assert len(candidates)==1
    parts=subdivide(parent,[candidates[0]['geometry']])
    assert sorted(p.area for p in parts)==[40000,40000]
    assert parts[0].union(parts[1]).equals(parent)
    assert candidates[0]['completion_evidence']['truck_access_inferred'] is False
    assert len(geography.roads)==2,'Boundary completion must not enter the driving network'


@pytest.mark.parametrize('options',[{'water':False},{'junction':False},{'obstruction':True},{'flanks':False}])
def test_natural_edge_completion_requires_all_independent_geometry_evidence(options):
    geography,road=gap_geography(**options)
    assert not natural_edge_completions(box(0,0,400,200),geography,[road])


def test_natural_edge_completion_respects_its_finite_search_distance():
    geography,road=gap_geography()
    assert not natural_edge_completions(box(0,0,400,200),geography,[road],maximum_metres=150)
