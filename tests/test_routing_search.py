"""Independent connection examples, fixed budgets and worker scheduling."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import itertools
import threading

import numpy as np
import pytest

from routing_app.connections import improve_connections, ranked_connections
from routing_app.engine import build_library, choose_variants, allocate
from routing_app.optimizer import fleet_cover, register_section_costs, solve_section_variants
from routing_app.parallel import bounded_map, workers
from routing_app.saved import section_library_key
from routing_app.sections import select_variants
from routing_app.sections import expand_variant
from routing_app.settings import settings


def test_ready_queue_replenishes_before_slowest_job_finishes():
    replacement_started=threading.Event()
    def work(i):
        if i==0:
            assert replacement_started.wait(2), 'A finished worker was left idle behind the slow job.'
        if i==2:
            replacement_started.set()
        return i
    with ThreadPoolExecutor(max_workers=2) as pool:
        pool.routing_queue_limit=2
        result=list(bounded_map(pool,work,range(3),ordered=False))
    assert sorted(result)==[0,1,2]


def test_section_search_retains_distinct_endpoints_within_one_limit():
    matrix=np.full((4,4),10.);np.fill_diagonal(matrix,0)
    orders=solve_section_variants(matrix,[0]*4,[0]*4,1,limit=4)
    # Every Hamiltonian order has the independent hand-calculated cost 30.
    assert all(sorted(o)==list(range(4)) for o in orders)
    assert all(sum(matrix[a,b] for a,b in zip(o,o[1:]))==30 for o in orders)
    assert len({(o[0],o[-1]) for o in orders})>=2
    assert len(orders)<=4


def test_small_exact_search_matches_asymmetric_brute_force_with_blocked_arcs():
    matrix=np.array([[0,4,1,np.inf],[1,0,2,6],[4,np.inf,0,1],[2,1,7,0]])
    incoming=[9,0,0,np.inf];outgoing=[0,11,2,3]
    def score(o):
        return incoming[o[0]]+sum(matrix[a,b] for a,b in zip(o,o[1:]))+outgoing[o[-1]]
    winners={}
    for order in sorted(itertools.permutations(range(4)),key=lambda o:(score(o),o)):
        if np.isfinite(score(order)):winners.setdefault((order[0],order[-1]),list(order))
    assert solve_section_variants(matrix,incoming,outgoing,1,limit=8)==list(winners.values())[:8]


def test_native_costs_match_directed_callback_at_depot_and_on_one_way_arcs():
    from types import SimpleNamespace
    capture=SimpleNamespace(RegisterTransitMatrix=lambda values:values)
    costs=register_section_costs(capture,None,np.array([[9,np.inf],[2.125,6]]),[7.125,8],[11,12])
    assert costs==[[0,10**9,1100],[212,0,1200],[712,800,0]]


@pytest.mark.parametrize('viable_exchange',[True,False])
def test_second_exchange_round_and_typed_library_cache(tmp_path,monkeypatch,viable_exchange):
    from routing_app import facility_search,engine
    import json
    cfg=settings({'streams':['garbage'],'local_solver_workers':1,'territory_policy':'return_window'})
    kinds={'A':'ASL','B':'ASL','C':'RL'}
    graph={'A':{'B'},'B':{'A'},'C':set()}
    partition={'areas':{'features':[{'id':s,'properties':{'pickup_type':k}} for s,k in kinds.items()]}}
    lib={'key':'all-equipment','sections':{s:{'garbage':[]} for s in kinds}}
    atoms=[dict(section=s,id=s,members=[s]) for s in kinds]
    exchange_cases=[]
    def evaluate(p,case,stream,groups,core,library,road,edges,progress,macro,seeds,return_candidates,prior_territories=None):
        rows=[]
        if prior_territories is not None:
            assert set(prior_territories)=={frozenset(['A']),frozenset(['B'])}
            exchange_cases.append(case['operating_equipment'])
        for owned in [[g['section']] for g in groups]+(list(seeds) if viable_exchange else []):
            rows.append(dict(sections=list(owned),sequence=list(owned),
                plan=dict(late_seconds=0,early_seconds=0,paid_seconds=30,seconds=30,overtime_seconds=0)))
        for s in edges:library['sections'][s]['garbage'].append({'checked':True})
        return rows,{'evaluated_orders':len(rows),'physical_site_territories':len(rows),
                     'evaluation_queues':{'connection_refinement':{'added_orders':1}}}
    monkeypatch.setattr(engine,'allocate',evaluate)
    monkeypatch.setattr(facility_search,'reunion_exchanges',lambda *args:{frozenset(['B','A'])})
    monkeypatch.setattr(facility_search,'consolidation_candidates',lambda *args:set())
    def allocate():
        return facility_search.allocate(partition,cfg,'garbage',atoms,{},lib,None,graph,lambda *a:None,
            (atoms,{},lib),[],{'yard':{},'garbage':{}},tmp_path,'source',{})
    selected,stats=allocate()
    assert stats['facility_search_rounds']==2
    assert len(selected)==(2 if viable_exchange else 3)
    assert stats['unchanged_fleet_cover_reused'] is (not viable_exchange)
    # One economic cover and one overtime comparison always run. A newly
    # viable exchange requires an additional whole-stream economic cover.
    assert sum(p['stage']=='return_window' for p in stats['fleet_solve_phases'])==2+viable_exchange
    assert exchange_cases==['ASL']
    assert set(json.loads((tmp_path/'routing-all-equipment.library.json').read_bytes())['sections'])==set(kinds)
    monkeypatch.setattr(engine,'allocate',lambda *a,**kw:pytest.fail('Expected complete cached pools'))
    assert allocate()[0]==selected


@pytest.mark.parametrize('workers',[1,2,3])
def test_fleet_workers_keep_one_exact_cover_and_unchanged_limits(workers,monkeypatch):
    monkeypatch.setattr('os.cpu_count',lambda:8)
    def candidate(ids,seconds):
        return {'sections':ids,'plan':{'seconds':seconds,'paid_seconds':seconds,
            'early_seconds':0,'late_seconds':0,'overtime_seconds':0}}
    choices=[candidate(['A'],40),candidate(['B'],40),candidate(['A','B'],55),candidate(['A','B'],59)]
    metrics=[]
    chosen,_=fleet_cover(['A','B'],choices,120,search_workers=workers,metrics=metrics)
    assert len(chosen)==1 and chosen[0]['plan']['seconds']==55
    assert metrics[0]['effective_workers']==1 and metrics[0]['limit_seconds']==12
    assert all(m['effective_workers']==workers for m in metrics[1:])
    trucks=next(m for m in metrics if m['stage']=='trucks')
    assert trucks['base_limit_seconds']==54 and 54 < trucks['limit_seconds'] <= 66
    assert all(m['base_limit_seconds']==6 for m in metrics[2:])
    for i,phase in enumerate(metrics):
        assert phase['limit_seconds']+sum(m['wall_seconds'] for m in metrics[:i]) <= 120.001
        if phase['reused_seconds']:
            assert phase['stage'] in ('trucks','paid_time')


def test_one_process_pool_is_reused_across_job_phases(monkeypatch):
    monkeypatch.setattr('os.cpu_count',lambda:8)
    with workers(4) as whole_job:
        with workers(4) as sections:
            assert sections is whole_job
        with workers(4) as territories:
            assert territories is whole_job


@pytest.mark.parametrize('key,value',[
    ('fleet_solver_workers',0),('fleet_solver_workers',4),('fleet_solver_workers',True),
    ('section_order_limit',1),('connection_refinement_limit',5)])
def test_invalid_search_settings_are_rejected(key,value):
    with pytest.raises(ValueError):settings({key:value})


class NumericRoad:
    fingerprint='directed-fixture'
    def __init__(self,costs=None):self.costs=costs or {};self.calls=0
    def cost(self,a,b):
        a=a['node'];b=b['node']
        return 0. if a==b else self.costs.get((a,b),1000.)
    def table(self,a,b):
        self.calls+=1
        matrix=np.array([[self.cost(x,y) for y in b] for x in a])
        return matrix,matrix.copy()
    def route(self,points):
        self.calls+=1
        return {'seconds':sum(self.cost(a,b) for a,b in zip(points,points[1:])),
                'meters':1.,'reversals':0}


def connection_fixture():
    cfg=settings({'streams':['garbage'],'local_solver_workers':1,'search_seconds_per_section':2,
        'crew_start':'06:00','pretrip_minutes':0,'break_minutes':0,'minimum_paid_hours':0,
        'earliest_return':'06:01','preferred_return':'06:01','latest_return':'07:00',
        'minimum_dump_fill_percent':0,'general_speed_factor':1,'active_speed_factor':1,
        'fleet_search_seconds':1,'garbage':{'use_observed_collection_pace':False}})
    points={s:{'node':s,'coordinate':[i,0],'bearing':0} for i,s in enumerate('pabcqyr')}
    groups=[{'id':s,'section':('A' if s in 'abc' else s),'count':1,'members':[s],
             'start':points[s],'end':points[s]} for s in 'pabcq']
    core={g['id']:{'seconds':0.,'meters':0.,'reversals':0} for g in groups}
    costs={('a','b'):10,('b','c'):30,('c','a'):35,
           ('p','a'):600,('p','b'):900,('p','c'):0,
           ('a','q'):900,('b','q'):0,('c','q'):600,
           ('y','p'):0,('q','r'):0,('r','y'):0}
    road=NumericRoad(costs)
    def variant(ids,joins):
        return {'groups':list(ids),'joins':joins,'internal_seconds':sum(joins),'reversals':0,
                'start':points[ids[0]],'end':points[ids[-1]]}
    lib={'sections':{'p':{'garbage':[variant('p',[])]},
                     'A':{'garbage':[variant('abc',[10,30])]},
                     'q':{'garbage':[variant('q',[])]}},
         'dispatch':{s:road.cost(points['y'],points[s]) for s in 'pabcq'},
         'to_rf':{'garbage':{s:road.cost(points[s],points['r']) for s in 'pabcq'}},
         'from_rf':{'garbage':{s:road.cost(points['r'],points[s]) for s in 'pabcq'}},
         'return':{'garbage':0}}
    candidate={'sections':['p','A','q'],'variants':[0,0,0],'sequence':list('pabcq'),
               'plan':{'late_seconds':0,'paid_seconds':1240}}
    return cfg,groups,core,lib,road,candidate


def test_missing_connection_order_is_generated_and_old_order_survives():
    cfg,groups,core,lib,road,candidate=connection_fixture();metrics={}
    affected=improve_connections([candidate],'garbage',cfg,lib,groups,core,None,road,None,lambda *a:None,metrics)
    assert affected=={'A'} and metrics['searches']==metrics['added_orders']==1
    orders=lib['sections']['A']['garbage']
    assert orders[0]['groups']==list('abc')
    assert list('cab') in [v['groups'] for v in orders]
    # Original: 600 entry + 10 + 30 inside + 600 exit = 1240.
    # New: zero entry + 35 + 10 inside + zero exit = 45.
    costs=[road.cost(groups[0]['end'],v['start'])+v['internal_seconds']+
           road.cost(v['end'],groups[-1]['start']) for v in orders]
    assert costs[0]==1240 and min(costs)==45
    assert all(sorted(v['groups'])==list('abc') for v in orders)


def test_detour_priority_uses_road_minutes_and_actual_dump_seams():
    cfg,groups,_,lib,road,candidate=connection_fixture()
    # Two competing section entrances occupy the same plotted point. The
    # directed road trip to A takes 600 s, and the trip to B takes 30 s.
    from collections import defaultdict
    units=defaultdict(list)
    for g in groups:units[g['section']].append(g)
    units['B']=units['A']
    lib['sections']['B']=deepcopy(lib['sections']['A'])
    other={**candidate,'sections':['p','B','q']}
    trips={('p','A'):600,('A','q'):600,('p','B'):30,('B','q'):30}
    def connector(a,i,b,j):return trips[a,b]
    ranked=ranked_connections([other,candidate],'garbage',cfg,lib,lib,units,connector)
    assert [s for s,_,_ in ranked]==['A','B']
    candidate['plan']['loads']=[{'end':1},{'end':4},{'end':5}]
    ranked=ranked_connections([candidate],'garbage',cfg,lib,lib,units,connector)
    assert ranked==[('A',('receiver','',0),('receiver','',0))]


def test_saved_connection_option_beats_individually_shorter_internal_order():
    cfg,groups,core,lib,road,candidate=connection_fixture()
    old=lib['sections']['A']['garbage'][0]
    new={**old,'groups':list('cab'),'joins':[35,10],'internal_seconds':45,
         'start':groups[3]['start'],'end':groups[2]['end']}
    lib['sections']['A']['garbage'].append(new)
    variants={s:v['garbage'] for s,v in lib['sections'].items()}
    joins={(a,i,b,j):road.cost(x['end'],y['start'])
        for a,xs in variants.items() for b,ys in variants.items() if a!=b
        for i,x in enumerate(xs) for j,y in enumerate(ys)}
    paths=choose_variants(['p','A','q'],variants,joins,cfg,'garbage',lib)
    def cost(path):
        return sum(variants[s][i]['internal_seconds'] for s,i in zip(['p','A','q'],path))+sum(
            joins[a,i,b,j] for a,i,b,j in [('p',path[0],'A',path[1]),('A',path[1],'q',path[2])])
    oracle=min(itertools.product(range(1),range(2),range(1)),key=cost)
    assert min(paths,key=cost)==list(oracle)==[0,1,0]
    assert cost(oracle)==45


def test_full_truck_search_costs_new_connection_without_duplicate_pickups():
    cfg,groups,core,lib,road,candidate=connection_fixture()
    partition={'areas':{'features':[{'id':s,'properties':{}} for s in ['p','A','q']]}}
    chosen,search=allocate(partition,cfg,'garbage',groups,core,lib,road,
                           {'p':{'A'},'A':{'p','q'},'q':{'A'}},lambda *a:None)
    assert len(chosen)==1 and sorted(chosen[0]['sequence'])==sorted('pabcq')
    assert chosen[0]['plan']['seconds']<1240
    assert chosen[0]['plan']['loads'][-1]['end']==5
    assert search['evaluation_queues']['screening']['completed']>0


def test_identical_searches_share_work_but_stream_records_are_independent(tmp_path):
    cfg,groups,core,lib,road,_=connection_fixture();groups=groups[:1]
    cfg['streams']=['garbage','recycling']
    point=groups[0]['start'];sites={s:point for s in ['yard','garbage','recycling']}
    result=build_library({},cfg,tmp_path,road,groups,core,sites,'fixture',lambda *a:None)
    assert result['performance']['search_jobs']==1
    assert result['performance']['deduplicated_jobs']==3
    a=result['sections']['p']['garbage'][0];b=result['sections']['p']['recycling'][0]
    assert a==b and a is not b
    calls=road.calls;cfg['search_seconds_per_section']=4
    build_library({},cfg,tmp_path,road,groups,core,sites,'fixture',lambda *a:None)
    # Gateway costs are reread, but the section's numeric road matrix is reused.
    assert road.calls-calls==4


def test_cache_keys_track_selected_streams_and_variant_settings():
    cfg=settings();base=section_library_key('a',cfg,{})
    for change in [{'streams':['garbage']},{'section_order_limit':6},{'connection_refinement_limit':0}]:
        assert section_library_key('a',{**cfg,**change},{})!=base
    assert section_library_key('a',cfg,{},version='library-2-portfolio')!=base


def test_variant_retention_never_admits_partial_or_reversed_service():
    rows=[{'groups':list('ab'),'internal_seconds':1},
          {'groups':list('abc'),'internal_seconds':40},
          {'groups':list('cab'),'internal_seconds':45}]
    selected=select_variants(rows,list('abc'),4)
    assert [v['groups'] for v in selected]==[list('abc'),list('cab')]


def test_context_order_expands_sites_without_reversing_a_directed_pass():
    cfg,groups,core,lib,road,_=connection_fixture()
    atoms=[]
    for group in groups:
        core[group['id']]={**core[group['id']],'legs':[{'seconds':5.,'reversals':0}]}
        for i in [1,2]:atoms.append({**group,'id':group['id']+':'+str(i),'road_pass':group['id']})
    variant={**lib['sections']['A']['garbage'][0],'groups':list('cab'),
             'joins':[35.,10.],'internal_seconds':60.}
    expanded=expand_variant(variant,atoms,core,cfg)
    assert expanded['groups']==['c:1','c:2','a:1','a:2','b:1','b:2']
    assert expanded['joins']==[5.,35.,5.,10.,5.]
    assert sum(expanded['joins'])==expanded['internal_seconds']==60.


def test_parallel_section_cancel_preserves_complete_checkpoint(tmp_path):
    cfg,groups,core,lib,road,_=connection_fixture();cfg['local_solver_workers']=2
    sites={s:groups[0]['start'] for s in ['yard','garbage']}
    def cancel(percent,message):
        if message.startswith('Completed section '):raise InterruptedError('after a complete checkpoint')
    with pytest.raises(InterruptedError):build_library({},cfg,tmp_path,road,groups,core,sites,'cancel',cancel)
    import json
    checkpoint=next(tmp_path.glob('*.library-progress.json'))
    complete=json.loads(checkpoint.read_text())['sections']
    assert len(complete)==1
    messages=[]
    result=build_library({},cfg,tmp_path,road,groups,core,sites,'cancel',lambda p,m:messages.append(m))
    assert set(result['sections'])=={'p','A','q'}
    assert any(m.startswith('Reusing completed section ') for m in messages)
