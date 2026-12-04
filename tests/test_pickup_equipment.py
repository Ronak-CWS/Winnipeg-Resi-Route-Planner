from collections import Counter
import math

import numpy as np
import pytest
from shapely.geometry import box,mapping

from partition_app.inputs import InputError,parse_upload
from routing_app import engine
from routing_app.equipment import for_equipment
from routing_app.optimizer import fleet_cover, load_plan
from routing_app.settings import load_limits, require_routable, settings


@pytest.mark.parametrize('heading,value',[('Equipment','ASL'),('PickupType',''),('PickupType','Back lane'),('PickupType','ASL/RL')])
def test_upload_requires_one_equipment_type(heading,value):
    data=f'AddressId,Latitude,Longitude,{heading}\n1,49.84,-97.16,{value}\n'
    with pytest.raises(InputError) as err:parse_upload(data.encode(),'Monday.csv')
    assert 'PickupType' in str(err.value) or 'PickupType' in str(err.value.errors)


def test_full_day_benchmarks_count_addresses_passed():
    cfg=settings({'general_speed_factor':1,'active_speed_factor':1})
    for kind,n in [('RL',1400),('ASL',1300)]:
        groups=[{'id':'a','count':n//2},{'id':'b','count':n//2}]
        for stream,number in [('garbage',2),('recycling',1)]:
            costs={'a':60,'b':60}
            plan=load_plan(groups,costs,[40],costs,costs,costs,80,for_equipment(cfg,stream,kind),stream)
            assert len(plan['loads'])==number and plan['daily_minimum_shortfall']==0
            assert sum(l['addresses'] for l in plan['loads'])==n
            assert sum(l['pickups'] for l in plan['loads'])==round(n*.9)
            assert all(l['pickups']<=plan['capacity'] for l in plan['loads'])


def test_operating_pace_and_stopped_time_can_be_outside_sensitivity_examples():
    cfg = settings({'garbage': {'active_collection_pickups_per_minute': 4, 'pickup_seconds': 11.5},
                    'recycling': {'pickup_seconds': 11.5}})
    assert cfg['garbage']['active_collection_pickups_per_minute'] == 4
    assert cfg['garbage']['observed_pickups_per_minute_high'] == 3.5
    assert cfg['recycling']['pickup_seconds'] == 11.5
    assert cfg['recycling']['pickup_seconds_high'] == 10
    for values in [{'recycling': {'pickup_seconds_low': 12, 'pickup_seconds_high': 10}},
                   {'garbage': {'observed_pickups_per_minute_low': 4.5, 'observed_pickups_per_minute_high': 4}}]:
        with pytest.raises(InputError):
            settings(values)


def test_truck_limits_inherit_stream_caps_and_respect_weight():
    # Legacy settings may already have a lower stream limit.
    cfg = settings({'garbage': {'capacity': 600, 'capacity_high': 620},
                    'recycling': {'truck_load_limits': {'RL': 1360}}})
    assert load_limits(cfg, 'garbage', 'ASL') == (620, 620)
    assert load_limits(cfg, 'recycling', 'ASL') == (1350, 1377)
    assert load_limits(cfg, 'recycling', 'RL') == (1350, 1360)
    cfg['garbage']['kg_per_pickup'] = 15
    cfg['garbage']['truck_load_limits']['ASL'] = 550
    assert load_limits(cfg, 'garbage', 'ASL') == (550, 550)
    assert load_limits(cfg, 'garbage', 'RL') == (600, 600)


def test_rl_garbage_daily_and_per_load_limits_apply_independently():
    cfg = settings()
    assert load_limits(cfg, 'garbage', 'RL') == (700, 700)
    assert load_limits(cfg, 'garbage', 'ASL') == (650, 650)
    assert load_limits(cfg, 'recycling', 'RL') == (1350, 1377)
    assert cfg['garbage']['daily_capacity']['ASL']['maximum'] == 1370
    assert settings({'garbage': {'daily_capacity': {'ASL': {'maximum': 1300}}}})['garbage']['daily_capacity']['ASL']['maximum'] == 1300
    assert cfg['recycling']['daily_capacity']['RL']['maximum'] == 1400
    def plan(a, b):
        groups = [{'id':'a','count':a}, {'id':'b','count':b}]
        zero = {'a':0, 'b':0}
        return load_plan(groups, zero, [0], zero, zero, zero, 0, for_equipment(cfg, 'garbage', 'RL'), 'garbage')
    upper = plan(777, 673)
    assert [load['pickups'] for load in upper['loads']] == [700,606]
    assert upper['daily_minimum_shortfall'] == 0 and upper['minimum_fill_pickups'] == 420
    assert plan(777,674) is None  # 1,451 addresses, both loads fit.
    assert plan(778,672) is None  # 1,450 addresses, first site exceeds 700 lifts.
    assert plan(675,675)['daily_minimum_shortfall'] == 0
    assert plan(675,674)['daily_minimum_shortfall'] == 1


def test_asl_daily_limit_counts_every_address_at_ninety_percent_setout():
    cfg=for_equipment(settings(),'garbage','ASL')
    def day(addresses):
        groups=[{'id':'a','count':685},{'id':'b','count':addresses-685}]
        zero={'a':0,'b':0}
        return load_plan(groups,zero,[0],zero,zero,zero,0,cfg,'garbage')
    allowed=day(1370)
    assert allowed['addresses_passed']==1370 and len(allowed['loads'])==2
    assert all(load['pickups']<=650 for load in allowed['loads'])
    assert day(1371) is None


def test_daily_minimum_prefers_an_in_range_fleet_without_adding_clock_time():
    def candidate(seconds, shortfall):
        return {'sections':['A'], 'plan':{'seconds':seconds,'late_seconds':0,'overtime_seconds':0,
                                         'daily_minimum_shortfall':shortfall}}
    choices = [candidate(180,10), candidate(200,0)]
    chosen, _ = fleet_cover(['A'], choices, 1)
    assert chosen == [choices[1]] and chosen[0]['plan']['seconds'] == 200


def test_saved_load_profiles_upgrade_once_and_preserve_lower_limits():
    old = {'garbage':{'capacity_high':650, 'truck_load_limits':{'ASL':620,'RL':None}}}
    current = settings(old)
    assert current['garbage']['truck_load_limits'] == {'ASL':620,'RL':700}
    assert settings(current) == current
    current['garbage']['truck_load_limits']['RL'] = None
    assert load_limits(settings(current),'garbage','RL') == (650,650)
    old['garbage']['truck_load_limits']['RL'] = 625
    assert load_limits(settings(old),'garbage','RL') == (625,625)
    old['garbage'].update(capacity_high=615, truck_load_limits={'RL':None})
    assert load_limits(settings(old),'garbage','RL') == (615,615)
    with pytest.raises(InputError, match='RL preferred daily minimum'):
        settings({'garbage':{'daily_capacity':{'RL':{'maximum':1349}}}})
    with pytest.raises(InputError, match='RL load limit'):
        settings({'garbage':{'truck_load_limits':{'RL':711}}})
    assert load_limits(settings({'garbage':{'truck_load_limits':{'RL':710}}}), 'garbage', 'RL') == (710,710)


def test_optional_organics_needs_its_own_operating_inputs():
    cfg = settings()
    assert 'organics' not in cfg['streams']
    assert cfg['organics']['truck_load_limits'] == {'ASL':None,'RL':None}
    cfg['streams'] = ['organics']
    with pytest.raises(InputError) as err:
        require_routable(cfg,[{'pickup_type':'RL'}])
    assert 'RL daily maximum' in str(err.value) and 'receiving site' in str(err.value)
    assert 'ASL' not in str(err.value)


def test_three_planned_organics_loads_respect_capacity_and_one_daily_break():
    cfg = settings({'streams':['organics'], 'organics':{'planned_loads':3.0,'pickup_seconds':10,
        'truck_load_limits':{'ASL':10.0},'daily_capacity':{'ASL':{'maximum':35.0,'preferred_min':31.0}},
        'receiver':dict(name='Test compost site',address='Test road',lat=49.9,lon=-97.2,
                        coordinate_source='Test',opens='06:00',closes='18:00',onsite_minutes=5)}})
    require_routable(cfg,[{'pickup_type':'ASL'}])
    groups = [dict(id=str(i),count=5) for i in range(6)]
    zero = {g['id']:0 for g in groups}
    plan = load_plan(groups, zero, [0]*5, zero, zero, zero, 0, for_equipment(cfg,'organics','ASL'), 'organics')
    assert [l['pickups'] for l in plan['loads']] == [9,9,9]
    assert type(plan['daily_minimum_shortfall']) is int and plan['daily_minimum_shortfall'] == 1
    assert plan['seconds'] == 15*60 + 30*60 + 27*10 + 3*5*60


@pytest.mark.parametrize(('stream','limit'), [('garbage',651),('recycling',1378),('recycling',0),('garbage',True),('garbage',3.25)])
def test_invalid_truck_limits_identify_equipment(stream, limit):
    with pytest.raises(InputError, match=stream.title()+' ASL load limit'):
        settings({stream: {'truck_load_limits': {'ASL': limit}}})


@pytest.mark.parametrize(('stream','high','tolerance'), [('garbage',650,1),('recycling',1350,2.01),('recycling',1351,2)])
def test_confirmed_stream_ceiling_bounds_truck_settings(stream, high, tolerance):
    with pytest.raises(InputError):
        settings({stream: {'capacity_high': high, 'capacity_tolerance_percent': tolerance}})


def test_equal_clock_splits_use_preferred_target_without_adding_time():
    groups = [dict(id=str(i), count=100) for i in range(12)]
    zero = {g['id']: 0 for g in groups}
    outcomes = []
    for target in (540, 630):
        cfg = settings({'garbage': {'capacity_low': 500, 'capacity': target, 'use_observed_collection_pace': False}})
        plan = load_plan(groups, zero, [0]*11, zero, zero, zero, 0, for_equipment(cfg, 'garbage', 'ASL'), 'garbage')
        assert plan['loads'][0]['pickups'] == target
        outcomes.append(plan['seconds'])
    assert outcomes[0] == outcomes[1]


@pytest.mark.parametrize('typed',[True,False])
def test_posttrip_counts_as_paid_work_after_yard_arrival(typed):
    cfg = settings({'minimum_paid_hours':0})
    if typed:
        cfg = for_equipment(cfg,'garbage','ASL')
    groups = [dict(id='a',count=300),dict(id='b',count=300)]
    zero = {'a':0,'b':0}
    def plan(minutes):
        return load_plan(groups,zero,[0],zero,zero,zero,0,{**cfg,'posttrip_minutes':minutes},'garbage')
    no_posttrip,with_posttrip=plan(0),plan(20)
    assert with_posttrip['early_seconds']==pytest.approx(no_posttrip['early_seconds'])
    assert with_posttrip['early_seconds']>0
    assert with_posttrip['seconds']-no_posttrip['seconds']==pytest.approx(1200)
    assert with_posttrip['paid_seconds']-no_posttrip['paid_seconds']==pytest.approx(1200)


def test_observed_garbage_pace_only_tops_up_collection_and_retains_driving_at_90_percent():
    cfg = for_equipment(settings(), 'garbage', 'ASL')
    groups = [dict(id='a', count=50), dict(id='b', count=50)]
    zero = {'a': 0, 'b': 0}
    plan = load_plan(groups, {'a': 150, 'b': 500}, [0], zero, zero, zero, 0, cfg, 'garbage')
    full_dwell = 50 * 12.5
    assert plan['loads'][0]['collection_seconds'] == pytest.approx(50 * 60 / 3.25 - .1 * full_dwell)
    assert plan['loads'][1]['collection_seconds'] == pytest.approx(500 + .9 * full_dwell)


def test_only_the_equipment_over_its_load_limit_needs_prior_subdivision(tmp_path, monkeypatch):
    from partition_app import geography
    cfg = settings({'streams':['garbage'], 'local_solver_workers':1, 'garbage':{'truck_load_limits':{'ASL':2}}})
    points = [dict(id=str(i), section='A', pickup_type='ASL' if i < 6 else 'RL') for i in range(12)]
    partition = {'status':'PROVISIONAL','points':points,'areas':{'features':[{'id':'A','properties':{}}]}}
    class Road:
        def close(self): pass
    def prepare(part, *args):
        counts = Counter(p['section'] for p in part['points'])
        return Road(), [dict(id=s, section=s, count=n) for s,n in counts.items()], {}, [], {}, {}, 'test'
    def inspect_split(part, groups, anchors, oversized, progress, geography):
        assert oversized == {'A-ASL'}
        return part, groups, []
    monkeypatch.setattr(engine, 'prepare', prepare)
    monkeypatch.setattr(geography, 'Geography', lambda: None)
    monkeypatch.setattr(engine, 'subdivide_overlong', inspect_split)
    with pytest.raises(ValueError, match='no verified subdivision: A-ASL'):
        engine.run(partition, cfg, tmp_path)


@pytest.mark.parametrize(('addresses','truck_limit'), [(1400,None),(1300,1200)])
def test_full_participation_respects_gate_wait_and_rechecks_load_capacity(addresses, truck_limit):
    cfg=for_equipment(settings({'recycling':{'truck_load_limits':{'RL':truck_limit}}}),'recycling','RL')
    cfg['recycling']['receiver']['opens']='07:00'
    route={'loads':[{'addresses_passed':10,'capacity':1377}],'load_count':1,
        'events':[{'type':'pickup','seconds':90},{'type':'receiver_wait','seconds':2610},{'type':'unload','seconds':900}]}
    full=engine.full_setout(route,{},'recycling',cfg,{},{},{},{},None,{})
    assert full['return']=='07:15' and full['elapsed_seconds']==3600
    # One recycling trip at 90%. Both the shared limit and a tighter RL-only
    # limit must trigger two real visits at 100%, retaining the two groups.
    cfg['recycling']['receiver']['opens']='06:00'
    def endpoint(n):return {'coordinate':[-97.15+n*.001,49.85],'bearing':0}
    unit={};anchors={};core={}
    for i in (0,1):
        key=str(i);members=[f'{i}-{j}' for j in range(addresses//2)]
        for ident in members:
            p=endpoint(i);anchors[ident]={**p,'original':p['coordinate'],'address':ident,'review':[],'pickup_type':'RL'}
        unit[key]=dict(id=key,count=len(members),members=members,start=endpoint(i),end=endpoint(i),section='A',road_name='Test St')
        core[key]=dict(seconds=0,meters=0,reversals=0,geometry=[])
    class Road:
        def table(self,a,b):return np.full((len(a),len(b)),30.),None
        def route(self,points):return dict(seconds=30,meters=40,reversals=0,geometry=[p['coordinate'] for p in points])
    sites={k:{**endpoint(i),'name':k} for i,k in enumerate(('yard','recycling'))}
    ans=engine.full_setout({'loads':[{'addresses_passed':addresses,'capacity':truck_limit or 1377}]},{'sequence':['0','1'],'sections':['A']},
        'recycling',cfg,unit,core,anchors,sites,Road(),{})
    assert ans['loads']==2 and ans['dump_positions_changed'] and ans['elapsed_seconds']>addresses*8.5+2*900


def test_mixed_parent_both_streams_and_clocks(tmp_path,monkeypatch):
    cfg=settings({'streams':['garbage','recycling','organics'],'local_solver_workers':1,'fleet_search_seconds':1,'search_seconds_per_section':1,
        'garbage':{'truck_load_limits':{'ASL':4,'RL':6}},
        'recycling':{'truck_load_limits':{'ASL':10,'RL':8}},
        'organics':{'planned_loads':1,'pickup_seconds':9,'truck_load_limits':{'ASL':9,'RL':7},
            'daily_capacity':{'ASL':{'maximum':4},'RL':{'maximum':5}},
            'receiver':dict(name='Test compost site',address='Test receiving road',lat=49.85,lon=-97.17,
                            opens='06:00',closes='18:00',onsite_minutes=13,coordinate_source='Test')},
        'minimum_dump_fill_percent':0,'general_speed_factor':1,'active_speed_factor':1})
    points=[{'id':str(i),'address':f'{i} Test St','section':'A','pickup_type':'ASL' if i<5 else 'RL',
        'access':'unknown','lon':-97.15+i*.0001,'lat':49.85} for i in range(1,9)]
    partition={'key':'fixture','partition_hash':'mixed','status':'PROVISIONAL','day':'MONDAY','points':points,
        'areas':{'type':'FeatureCollection','features':[{'id':'A','type':'Feature','properties':{'id':'A'},'geometry':mapping(box(-97.16,49.84,-97.14,49.86))}]}}
    class Road:
        requests=0;hits=0
        def facility(self,r):return {**r,'coordinate':[r['lon'],r['lat']]}
        def table(self,a,b):return np.full((len(a),len(b)),30.),None
        def route(self,stops):
            coords=[a['coordinate'] for a in stops];n=len(coords)-1
            legs=[dict(seconds=30.,meters=60.,geometry=[a,b],reversals=0,arrival_bearing=0,departure_bearing=0) for a,b in zip(coords,coords[1:])]
            return dict(seconds=30.*n,meters=60.*n,geometry=coords,reversals=0,legs=legs)
        def close(self):pass
    def groups(part,inventory):
        anchors={};passes=[]
        for s in {p['section'] for p in part['points']}:
            members=[]
            for p in part['points']:
                if p['section']!=s:continue
                a={**p,'coordinate':[p['lon'],p['lat']],'original':[p['lon'],p['lat']],'bearing':0,'review':[],'road_name':'Test St'}
                anchors[p['id']]=a;members.append(p['id'])
            passes.append(dict(id=s,section=s,members=members,count=len(members),road_name='Test St',start=anchors[members[0]],end=anchors[members[-1]]))
        return passes,anchors,[]
    monkeypatch.setattr(engine,'inventory',lambda *a:{'source_hash':'test'})
    monkeypatch.setattr(engine,'make_groups',groups)
    monkeypatch.setattr(engine,'OSRM',lambda *a:Road())
    result=engine.run(partition,cfg,tmp_path)
    # Real early returns must remain JSON numbers in the fleet-iteration audit.
    import json
    json.dumps(result,allow_nan=False)
    assert len(result['routes'])==6
    for stream in cfg['streams']:
        routes=[r for r in result['routes'] if r['stream']==stream]
        assert {r['equipment'] for r in routes}=={'ASL','RL'}
        assert Counter(s['AddressId'] for r in routes for s in r['stops'])==Counter(p['id'] for p in points)
        for r in routes:
            assert all(s['PickupType']==r['equipment'] for s in r['stops'])
            assert all(l['capacity']==cfg[stream]['truck_load_limits'][r['equipment']] for l in r['loads'])
            assert r['load_count']==(2 if stream=='garbage' else 1)
            assert math.isclose(r['elapsed_seconds'],r['estimated_seconds_before_replay'],abs_tol=.0001)
            assert math.isclose(r['setout_100']['elapsed_seconds']-r['elapsed_seconds'],4*.1*cfg[stream]['pickup_seconds'],abs_tol=.0001)
        assert result['validation'][stream]['equipment_matches']
