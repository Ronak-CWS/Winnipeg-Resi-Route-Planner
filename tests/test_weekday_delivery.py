import csv
import io
import json
from types import SimpleNamespace
import pytest

from routing_app import api
from partition_app import server
from routing_app.validation import yard_return_window


@pytest.mark.parametrize(('arrival','met'), [(53999.9,False),(54000,True),(61200,True),(61200.1,False)])
def test_yard_window_uses_exact_arrival_and_includes_both_endpoints(arrival,met):
    result={'routes':[{'stream':'garbage','yard_arrival_seconds':arrival,'return':'15:00'}]}
    assert yard_return_window(result)['met'] is met


def test_posttrip_and_rounded_old_clocks_cannot_hide_an_early_return():
    result={'settings':{'streams':['garbage','recycling'],'posttrip_minutes':15},'routes':[
        {'stream':'garbage','start':'06:15','elapsed_seconds':8*3600+48*60,'return':'15:03'},
        {'stream':'recycling','return':'17:15'}]}
    window=yard_return_window(result)
    assert not window['met'] and window['streams']['garbage']['early']==1
    assert window['streams']['recycling']['unverified']==1
    assert not yard_return_window({'settings':{'streams':['garbage','recycling']},
        'routes':[{'stream':'garbage','return':'16:00'}]})['met']


def test_rejected_attempt_preserves_previous_schedule_and_separates_review_download(tmp_path,monkeypatch):
    delivery=tmp_path/'delivery';delivery.mkdir()
    cache=tmp_path/'cache';cache.mkdir()
    host=SimpleNamespace(CACHE=cache,DELIVERY=delivery,STATE={'day':'MONDAY'},write_atomic=server.write_atomic)
    handler=SimpleNamespace(reply=lambda data,code=200,**headers:(code,data,headers))
    monkeypatch.setattr(api,'truck_map',lambda r:b'offline review map')
    route={'id':'G-01','stream':'garbage','equipment':'ASL','sections':['MON-001'],
        'start':'06:15','return':'15:00','elapsed_seconds':31500,'paid_seconds':31500,'overtime_seconds':2700,
        'load_count':2,'pickups':1,'km':1,'active_pickups_per_minute':4,'status':'OVERTIME',
        'stops':[{'AddressId':'001'}],'geometry':{'features':[]}}
    def result(key,route):
        return {'key':key*64,'day':'MONDAY','partition_hash':'same','access_reviews':[],'version':api.VERSION,'routes':[route]}
    good=result('a',route)
    for r in [good,result('b',{**route,'return':'14:48','elapsed_seconds':30780})]:
        api.dump(cache/f"routing-{r['key']}.result.json",r)
        window=api.publish(host,r)
    assert not window['met']
    assert api.current(cache,'MONDAY')['key']==good['key'] and api.latest(cache,'MONDAY')['key']==r['key']
    with (delivery/'Monday_route_schedules.csv').open(encoding='utf-8-sig') as f:
        assert next(csv.DictReader(f))['Return']=='15:00'
    with (delivery/'Monday_return_window_review_route_schedules.csv').open(encoding='utf-8-sig') as f:
        row=next(csv.DictReader(f));assert (row['Return'],row['PlanStatus'])==('14:48','REVIEW_ONLY')
    for kind in ('maps','package','schedules','pickups','roads','areas','review'):
        code,_,_=api.get(handler,host,'/api/routing/download',{'kind':[kind]})
        assert code==409
        code,_,headers=api.get(handler,host,'/api/routing/download',{'kind':[kind],'review':['1']})
        assert code==200 and 'return_window_review' in headers['filename']
    assert api.get(handler,host,'/api/routing/download',{'kind':['maps'],'key':[good['key']]})[0]==200


def test_saved_routing_day_is_never_inferred_from_the_open_partition(tmp_path):
    key='a'*64
    (tmp_path/'current-routing.json').write_text(json.dumps({'key':key,'partition_hash':'old'}))
    routes=[{'stream':'garbage','start':'06:15','elapsed_seconds':33300}]
    (tmp_path/f'routing-{key}.result.json').write_text(json.dumps({'day':'MONDAY','routes':routes}))
    assert api.current(tmp_path,'MONDAY')['key']==key
    assert api.current(tmp_path,'TUESDAY') is None
    second='b'*64
    (tmp_path/f'routing-{second}.result.json').write_text(json.dumps({'day':'TUESDAY','routes':routes}))
    (tmp_path/'current-routing-tuesday.json').write_text(json.dumps({'key':second,'day':'TUESDAY'}))
    assert api.current(tmp_path,'TUESDAY')['key']==second
    assert api.current(tmp_path,'MONDAY')['key']==key


def test_tuesday_routing_exports_are_day_specific(monkeypatch):
    monkeypatch.setattr(api,'truck_map',lambda result:b'Tuesday review')
    route={'id':'G-01','stream':'garbage','equipment':'ASL','sections':['TUE-001'],
           'pickups':1,'load_count':1,'start':'06:15','return':'15:30','paid_seconds':33300,
           'overtime_seconds':4500,'km':50,'status':'PROVISIONAL','active_pickups_per_minute':3,
           'stops':[{'AddressId':'0001','Section':'TUE-001'}],
           'geometry':{'type':'FeatureCollection','features':[]}}
    result={'day':'TUESDAY','routes':[route],'access_reviews':[],'version':api.VERSION}
    files=api.export_files(result)
    assert len(files)==6 and all(n.startswith('Tuesday_') for n in files)
    for name in ['Tuesday_route_schedules.csv','Tuesday_route_pickup_order.csv']:
        rows=list(csv.DictReader(io.StringIO(files[name].decode('utf-8-sig'))))
        assert len(rows)==1 and rows[0]['CollectionDay']=='TUESDAY'
    assert json.loads(files['Tuesday_route_lines.geojson'])['day']=='TUESDAY'


def test_publishing_tuesday_preserves_the_previous_monday_route(tmp_path,monkeypatch):
    delivery=tmp_path/'delivery';delivery.mkdir()
    cache=tmp_path/'cache';cache.mkdir()
    accepted=delivery/'Monday_route_schedules.csv';accepted.write_bytes(b'accepted Monday')
    old={'key':'a'*64,'partition_hash':'monday-hash','day':'MONDAY'}
    (cache/'current-routing.json').write_text(json.dumps(old))
    routes=[{'stream':'garbage','start':'06:15','elapsed_seconds':33300}]
    (cache/f"routing-{old['key']}.result.json").write_text(json.dumps({**old,'routes':routes}))
    monkeypatch.setattr(api,'export_files',lambda result:{'Tuesday_route_schedules.csv':b'Tuesday'})
    host=SimpleNamespace(CACHE=cache,DELIVERY=delivery,write_atomic=server.write_atomic)
    new={'key':'b'*64,'partition_hash':'tuesday-hash','day':'TUESDAY'}
    (cache/f"routing-{new['key']}.result.json").write_text(json.dumps({**new,'routes':routes}))
    api.publish(host,{**new,'routes':routes})
    assert accepted.read_bytes()==b'accepted Monday'
    assert api.current(cache,'MONDAY')==old and api.current(cache,'TUESDAY')==new


@pytest.mark.parametrize('elapsed',[0,601])
def test_publishing_tuesday_partition_preserves_the_accepted_monday(tmp_path,monkeypatch,elapsed):
    delivery=tmp_path/'delivery';delivery.mkdir()
    cache=tmp_path/'cache';cache.mkdir()
    old={'key':'a'*64,'day':'MONDAY'}
    new={'key':'b'*64,'day':'TUESDAY','status':'PROVISIONAL','summary':{'addresses':2}}
    for ext in ['areas.geojson','assignments.csv','review.json']:
        (delivery/f'Monday_partition_{ext}').write_bytes(b'accepted Monday')
        (cache/f"{new['key']}.{ext}").write_bytes(b'new Tuesday')
    (cache/f"{new['key']}.result.json").write_text(json.dumps(new))
    monkeypatch.setattr(server,'DELIVERY',delivery);monkeypatch.setattr(server,'CACHE',cache)
    monkeypatch.setattr(server,'STATE',{'current':old['key'],'day':'MONDAY','active':'job','active_kind':'partition'})
    monkeypatch.setattr(server,'JOBS',{'job':{'progress':0}})
    times=iter([0,elapsed,elapsed,elapsed])
    monkeypatch.setattr(server.time,'monotonic',lambda:next(times))
    server.run_job('job',None,None,new['key'])
    assert server.JOBS['job']['state']=='done'
    assert json.loads((cache/'current-monday.json').read_text())==old
    assert json.loads((cache/'current-tuesday.json').read_text())=={'key':new['key'],'day':'TUESDAY'}
    for ext in ['areas.geojson','assignments.csv','review.json']:
        assert (delivery/f'Monday_partition_{ext}').read_bytes()==b'accepted Monday'
        assert (delivery/f'Tuesday_partition_{ext}').read_bytes()==b'new Tuesday'


def test_partition_time_limit_preserves_previous_result(monkeypatch):
    monkeypatch.setattr(server,'STATE',{'current':'accepted','day':'MONDAY','active':'job','active_kind':'partition'})
    monkeypatch.setattr(server,'JOBS',{'job':{'progress':0}})
    times=iter([0,server.PARTITION_SECONDS+1])
    monkeypatch.setattr(server.time,'monotonic',lambda:next(times))
    server.run_job('job',None,None,'b'*64)
    assert server.JOBS['job']['state']=='error'
    assert '30-minute' in server.JOBS['job']['message']
    assert server.STATE['current']=='accepted' and server.STATE['day']=='MONDAY'
    assert server.STATE['active'] is None
