"""Routing jobs share the app's single worker and existing delivery/audit area."""
import csv
import hashlib
import io
import json
import re
import time
import traceback
import uuid
import zipfile
from functools import lru_cache
from pathlib import Path

from . import VERSION
from .territory import protect_blocks, whole_sections
from .engine import run, dump
from .settings import settings, DEFAULTS, require_routable, clock_label, clock_seconds
from .maps import truck_map
from .validation import yard_return_window
from partition_app.inputs import InputError
from partition_app.days import day_label, normalize_day


def key_for(partition,cfg):
    code=b''.join(p.name.encode()+p.read_bytes() for p in sorted(Path(__file__).parent.glob('*.py')))
    code+=(Path(__file__).resolve().parents[1]/'web/truck-review.html').read_bytes()
    return hashlib.sha256(code+json.dumps([VERSION,partition.get('day','MONDAY'),partition['partition_hash'],cfg],sort_keys=True).encode()).hexdigest()


def _pointer(cache, day, name):
    selected=normalize_day(day)
    if day and not selected:raise InputError('Choose a valid collection day.')
    paths=([cache/f'{name}-{selected.lower()}.json'] if selected else [])+[cache/f'{name}.json']
    for path in paths:
        if not path.exists():continue
        saved=json.loads(path.read_text())
        saved_day=saved.get('day') or load(cache,saved['key']).get('day','MONDAY')
        if not selected or selected==saved_day:return {**saved,'day':saved_day}
    return None


@lru_cache(maxsize=32)
def _saved_window_met(cache, key):
    result = load(cache, key)
    return not result.get('pending_pickups') and yard_return_window(result)['met']


def current(cache, day=None):
    saved = _pointer(cache, day, 'current-routing')
    if saved and (cache/f"routing-{saved['key']}.result.json").is_file() and _saved_window_met(cache, saved['key']):
        return saved
    return None


def latest(cache, day=None):
    return _pointer(cache, day, 'latest-routing') or _pointer(cache, day, 'current-routing')


def load(cache,key):
    if not re.fullmatch('[a-f0-9]{64}',key or ''):raise FileNotFoundError('Unknown routing result.')
    result=json.loads((cache/f'routing-{key}.result.json').read_text(encoding='utf-8'))
    cfg=result.get('settings',{})
    if cfg.get('posttrip_minutes'):
        for route in result.get('routes',[]):
            if 'yard_arrival_seconds' in route or route.get('elapsed_seconds') is None:
                continue
            # Older versions displayed the end of post-trip work as the yard arrival.
            start=clock_seconds(route['start'])
            arrival=start+route['elapsed_seconds']-60*cfg['posttrip_minutes']
            route['yard_arrival_seconds']=arrival
            route['return']=clock_label(arrival)
            route['early_seconds']=max(0,clock_seconds(cfg['earliest_return'])-arrival)
            route['late_seconds']=max(0,arrival-clock_seconds(cfg['latest_return']))
            route['preferred_return_shortfall_seconds']=max(0,clock_seconds(cfg.get('preferred_return',cfg['earliest_return']))-arrival)
            route['status']=('UNDERFILLED_DAY' if route['early_seconds'] else 'OVER_LATEST_RETURN' if route['late_seconds']
                             else 'OVERTIME' if route.get('overtime_seconds') else 'WITHIN_PREFERRED_DAY')
            full=route.get('setout_100')
            if full and full.get('elapsed_seconds') is not None:
                full_arrival=start+full['elapsed_seconds']-60*cfg['posttrip_minutes']
                full.update({'return':clock_label(full_arrival),'latest_return_met':full_arrival<=clock_seconds(cfg['latest_return'])})
    return result


def summary(result):
    window=yard_return_window(result)
    status={} if window['met'] or protect_blocks(result.get('settings',{})) else {'status':'TIME_LIMITS_UNMET','fleet_recommendation_supported':False}
    return {**result,'routes':[{k:v for k,v in r.items() if k not in {'geometry','stops','events','legs'}} for r in result['routes']],
            'access_reviews':result['access_reviews'][:40],'access_review_count':len(result['access_reviews']),
            'return_window':window,**status,'current_engine_version':VERSION,'requires_recalculation':result['version']!=VERSION}


def csv_bytes(rows,fields=None):
    output=io.StringIO(newline='');fields=fields or list(rows[0])
    writer=csv.DictWriter(output,fieldnames=fields,extrasaction='ignore');writer.writeheader()
    for row in rows:
        safe={k:(json.dumps(v) if isinstance(v,(list,dict)) else v) for k,v in row.items()}
        # Spreadsheet consumers must not execute uploaded address strings.
        for k,v in safe.items():
            if isinstance(v,str) and v.startswith(('=','+','-','@')):safe[k]="'"+v
        writer.writerow(safe)
    return output.getvalue().encode('utf-8-sig')


def delivery_label(result,window):
    label=day_label(result.get('day','MONDAY'))
    if result.get('pending_pickups'):
        return label+'_pending_pickup_review'
    if window['met']:
        return label
    if result.get('settings',{}).get('territory_policy')=='productive_blocks':
        return label+'_productive'
    if whole_sections(result.get('settings',{})):
        return label+'_community'
    return label+'_return_window_review'


def export_files(result):
    day=result.get('day','MONDAY')
    window=yard_return_window(result)
    label=delivery_label(result,window)
    plan_status='RETURN_WINDOW_MET' if window['met'] else 'COMMUNITY_PLAN_OUTSIDE_TARGET' if whole_sections(result.get('settings',{})) else 'REVIEW_ONLY'
    if result.get('settings',{}).get('territory_policy')=='productive_blocks' and not window['met']:
        plan_status='PRODUCTIVE_PLAN_OUTSIDE_TARGET'
    if result.get('pending_pickups'):
        plan_status = 'PICKUP_ACCESS_PENDING'
    schedules=[];stops=[];features=[]
    for route in result['routes']:
        schedules.append({'CollectionDay':day,'PlanStatus':plan_status,'Truck':route['id'],'Stream':route['stream'],'Equipment':route['equipment'],
            'Depot':route.get('depot_name',result.get('settings',{}).get('yard',{}).get('name','')),
            'Receiver':route.get('receiver_name',result.get('settings',{}).get(route['stream'],{}).get('receiver',{}).get('name','')),
            'Sections':' / '.join(route.get('planning_sections',route['sections'])),
            'WorkAreas':' / '.join(route['sections']),'Pickups':route['pickups'],'Loads':route['load_count'],
            'Start':route['start'],'Return':route['return'],'PaidHours':round(route['paid_seconds']/3600,3),
            'OvertimeMinutes':round(route['overtime_seconds']/60,1),'Kilometres':round(route['km'],2),
            'Status':route['status'],'ActivePickupsPerMinute':round(route['active_pickups_per_minute'],2)})
        if route.get('setout_100'):
            full=route['setout_100']
            schedules[-1].update(AddressesPassed=route['addresses_passed'],ExpectedPickups90=route['expected_pickups'],
                ElapsedHours90=round(route['elapsed_seconds']/3600,3),ElapsedHours100=round(full['elapsed_seconds']/3600,3) if full['elapsed_seconds'] is not None else None,
                Return100=full['return'],Loads100=full['loads'])
            if 'daily_capacity' in route:
                schedules[-1].update(DailyPreferredMinimum=route['daily_capacity']['preferred_min'],
                    DailyAddressMaximum=route['daily_capacity']['maximum'],MaximumPickupsPerLoad=route['loads'][0]['capacity'])
            elif 'ten_hour_address_benchmark' in route:
                schedules[-1]['TenHourAddressBenchmark']=route['ten_hour_address_benchmark']
        stops.extend({'CollectionDay':day,'PlanStatus':plan_status,'Depot':schedules[-1]['Depot'],'Receiver':schedules[-1]['Receiver'],**s} for s in route['stops']);features.extend(route['geometry']['features'])
    pending = {f'{label}_pending_pickups.csv':csv_bytes(result['pending_pickups'])} if result.get('pending_pickups') else {}
    return {**pending,f'{label}_route_schedules.csv':csv_bytes(schedules),f'{label}_route_pickup_order.csv':csv_bytes(stops),
        f'{label}_route_lines.geojson':json.dumps({'type':'FeatureCollection','day':day,'plan_status':plan_status,'features':features},separators=(',',':')).encode(),
        f'{label}_route_work_areas.geojson':json.dumps({**result.get('work_areas',{'type':'FeatureCollection','features':[]}),'day':day,'plan_status':plan_status},separators=(',',':')).encode(),
        f'{label}_truck_route_maps.html':truck_map(result),
        f'{label}_routing_review.json':json.dumps(summary(result),ensure_ascii=False,indent=2).encode()}


def _save_pointer(cache, name, saved):
    previous=_pointer(cache,None,name)
    if previous:
        day_path=cache/f"{name}-{previous['day'].lower()}.json"
        if not day_path.exists():dump(day_path,previous)
    dump(cache/f"{name}-{saved['day'].lower()}.json",saved)
    dump(cache/f'{name}.json',saved)


def publish(host,result):
    window=yard_return_window(result)
    for name,content in export_files(result).items():host.write_atomic(host.DELIVERY/name,content)
    saved={'key':result['key'],'partition_hash':result['partition_hash'],'day':result.get('day','MONDAY')}
    if not result.get('pending_pickups') and (window['met'] or whole_sections(result.get('settings',{}))):
        _save_pointer(host.CACHE,'current-routing',saved)
    _save_pointer(host.CACHE,'latest-routing',saved)
    return window


def worker(host,job_id,partition,cfg,key):
    started=time.monotonic()
    def progress(percent,message):
        with host.LOCK:
            job=host.JOBS[job_id]
            if job.get('cancelled'):raise InterruptedError('Routing cancelled. Completed road calculations remain cached; the previous result is preserved.')
            if time.monotonic()-started>7200:raise TimeoutError('The two-hour local calculation budget was reached. Cached work is preserved.')
            if percent is not None:job['progress']=max(job['progress'],round(percent))
            job.update(message=message,elapsed_seconds=round(time.monotonic()-started))
    try:
        path=host.CACHE/f'routing-{key}.result.json'
        cached=path.exists()
        if cached:
            result=load(host.CACHE,key);progress(97,'Reusing this complete routing scenario')
        else:
            result=run(partition,cfg,host.CACHE,progress);result['key']=key
            dump(path,result)
        progress(99,'Saving route schedules, pickup orders and road lines')
        window=publish(host,result)
        day=day_label(result.get('day','MONDAY'))
        message=(f"{day} routes calculated within the yard-return window." if window['met'] else
                 f"No complete {day} plan found within {window['earliest']}–{window['latest']}. Review saved.")
        if whole_sections(cfg):
            message=f"{day} community routes calculated. Actual yard returns are available by truck."
        if cfg.get('territory_policy')=='productive_blocks':
            message=f"{day} fleet calculated with protected blocks. Check the measured yard returns by truck."
        if result.get('pending_pickups'):
            message += f" Pending pickups outside truck schedules: {len(result['pending_pickups'])}."
        with host.LOCK:host.JOBS[job_id].update(state='done',progress=100,message=message,result=key,cached=cached,return_window_met=window['met'])
    except InterruptedError as exc:
        with host.LOCK:host.JOBS[job_id].update(state='cancelled',message=str(exc))
    except Exception as exc:
        traceback.print_exc()
        with host.LOCK:host.JOBS[job_id].update(state='error',message=str(exc))
    finally:
        with host.LOCK:host.STATE['active']=None;host.STATE['active_kind']=None


def get(handler,host,path,query):
    if path=='/api/routing/settings':
        day=query.get('day',[host.STATE.get('day')])[0]
        saved=latest(host.CACHE,day)
        operating=current(host.CACHE,day)
        config_path=host.CACHE/'routing-settings.json'
        cfg=settings(json.loads(config_path.read_text(encoding='utf-8'))) if config_path.exists() else settings(load(host.CACHE,saved['key'])['settings']) if saved else settings()
        return handler.reply({'settings':cfg,'current':operating,'latest':saved,'version':VERSION})
    key=query.get('key',[None])[0] or (latest(host.CACHE,host.STATE.get('day')) or {}).get('key','')
    result=load(host.CACHE,key)
    if path=='/api/routing/result':return handler.reply(summary(result))
    if path=='/api/routing/route':
        ident=query.get('id',[''])[0]
        route=next((r for r in result['routes'] if r['id']==ident),None)
        if route is None:raise FileNotFoundError('Unknown truck route.')
        return handler.reply({**route,'review_only':not protect_blocks(result.get('settings',{})) and not yard_return_window(result)['met']})
    if path=='/api/routing/download':
        kind=query.get('kind',['package'])[0]
        window=yard_return_window(result)
        label=delivery_label(result,window)
        if not window['met'] and not protect_blocks(result.get('settings',{})):
            if query.get('review')!=['1']:
                return handler.reply({'error':f"No complete plan met the {window['earliest']}–{window['latest']} yard-return window. Open the return-window review to inspect these trucks."},409)
        if kind=='maps':
            return handler.reply(truck_map(result),content_type='text/html; charset=utf-8',
                                 filename=f'{label}_truck_route_maps.html',offline_document=True)
        files=export_files(result)
        names={'schedules':f'{label}_route_schedules.csv','pickups':f'{label}_route_pickup_order.csv',
               'roads':f'{label}_route_lines.geojson','areas':f'{label}_route_work_areas.geojson','review':f'{label}_routing_review.json'}
        if kind=='package':
            buffer=io.BytesIO()
            with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:
                for name,content in files.items():archive.writestr(name,content)
            return handler.reply(buffer.getvalue(),content_type='application/zip',filename=f'{label}_routing.zip')
        if kind not in names:raise FileNotFoundError('Unknown routing export.')
        name=names[kind]
        return handler.reply(files[name],content_type='text/html; charset=utf-8' if name.endswith('.html') else 'text/csv; charset=utf-8' if name.endswith('csv') else 'application/json',filename=name)
    raise FileNotFoundError('Unknown routing operation.')


def start(handler,host,payload):
    with host.LOCK:
        if host.STATE['active']:return handler.reply({'error':'A local calculation is already running.','job_id':host.STATE['active']},409)
        partition=host.load_result(payload.get('partition_key') or host.STATE['current'] or '')
        from .validation import partition_failure
        failure=partition_failure(partition)
        if failure:return handler.reply({'error':failure},422)
        if any(p.get('pickup_type') not in ('ASL','RL') for p in partition.get('points',[])):
            return handler.reply({'error':'Upload addresses with PickupType ASL or RL and create service areas before generating routes from this saved plan.'},422)
        cfg=settings(payload.get('settings'))
        require_routable(cfg, [p for p in partition.get('points', []) if not p.get('pickup_hold')])
        dump(host.CACHE/'routing-settings.json',cfg)
        key=key_for(partition,cfg);job_id=uuid.uuid4().hex
        host.JOBS[job_id]={'id':job_id,'kind':'routing','state':'running','progress':0,
                         'message':'Preparing complete sections and operating inputs','cancelled':False}
        host.STATE['active']=job_id;host.STATE['active_kind']='routing'
        host.POOL.submit(worker,host,job_id,partition,cfg,key)
        return handler.reply({'job_id':job_id},202)
