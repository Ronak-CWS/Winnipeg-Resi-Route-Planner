"""One self-contained HTML review map; zero external requests or tile providers."""
import hashlib
import json
import re
import uuid
from functools import cache
from pathlib import Path

from shapely.geometry import Point, shape
from shapely.strtree import STRtree

from partition_app.days import day_label
from .roads import normalized
from .validation import yard_return_window

ROOT=Path(__file__).resolve().parents[1]

CIVIC_PREFIX = re.compile(
    r"^\s*(?:(?:(?:unit|apt|suite|ste)\.?\s*|#)?[\w]+\s*[-/,]\s*)?"
    r"\d+[a-z]?(?:\s+\d+/\d+)?\s+", re.IGNORECASE)
UNIT_SUFFIX = re.compile(r"(?:\s*,\s*|\s+)(?:(?:unit|apt|suite|ste)\b|#)", re.IGNORECASE)


def address_street_label(address, city_names):
    street, has_civic = CIVIC_PREFIX.subn("", address.strip(), count=1)
    street = UNIT_SUFFIX.split(street, maxsplit=1)[0].strip(" ,")
    official = city_names.get(normalized(street))
    if official:
        return official
    if has_civic and any(c.isalpha() for c in street):
        return street
    return None


def map_routes(routes, roads, neighbourhoods):
    """Identify the street and municipal neighbourhood of each assigned property."""
    city_names = {normalized(r['full_name']): r['full_name'] for r in roads if r.get('full_name')}
    boundaries = STRtree([shape(n['location']) for n in neighbourhoods])

    @cache
    def neighbourhood_at(lon, lat):
        matches = boundaries.query(Point(lon, lat), predicate='intersects')
        names = {neighbourhoods[i]['name'] for i in matches}
        return names.pop() if len(names) == 1 else None

    mapped = []
    for route in routes:
        stops = []
        for s in route['stops']:
            stop = {k: s[k] for k in ('AddressId', 'Address', 'Section', 'WorkArea', 'Load', 'Sequence',
                    'Latitude', 'Longitude', 'PickupLatitude', 'PickupLongitude', 'TravelBearing',
                    'EstimatedServiceTime', 'AccessIssues')}
            stop.update({k: s.get(k) for k in ('PickupRoad', 'PickupOffsetM', 'AccessBasis',
                                                'PickupType', 'CollectionAccess')})
            stop['AddressStreet'] = address_street_label(s['Address'], city_names) if s['Address'] != s['AddressId'] else None
            stop['Neighbourhood'] = neighbourhood_at(s['Longitude'], s['Latitude'])
            stops.append(stop)
        mapped.append({**{k: v for k, v in route.items() if k not in {'legs', 'events', 'stops'}}, 'stops': stops})
    return mapped


def truck_map(result):
    assets=ROOT/'outputs/2026-11-04_monday_map/audit/assets'
    template=(ROOT/'web/truck-review.html').read_text(encoding='utf-8')
    street_detail=(ROOT/'web/truck-street-detail.js').read_text(encoding='utf-8')
    template=template.replace('/* STREET_DETAIL_JS */', street_detail)
    key=hashlib.sha256((result['key']+template).encode()+Path(__file__).read_bytes()).hexdigest()
    cached=assets.parent/'partition_app'/f'routing-{key}.review.html'
    if cached.exists():return cached.read_bytes()
    geography=ROOT/'data/reference/partition_geography'
    roads=json.loads((geography/'roads.json').read_text())
    context=[]
    for f in json.loads((geography/'physical_features.geojson').read_text())['features']:
        if f['properties']['category'] in {'waterway','water_area','railway','landuse'}:
            context.append({'type':'Feature','geometry':f['geometry'],'properties':{'name':f['properties'].get('name',''),'kind':f['properties']['category']}})
    for p in json.loads((geography/'parks.json').read_text()):
        context.append({'type':'Feature','geometry':p['polygon'],'properties':{'name':p.get('park_name',''),'kind':'park'}})
    # Leaflet draws these on one canvas. The street grid must stay above filled land.
    context.extend({'type':'Feature','geometry':r['the_geom'],
                    'properties':{'name':r.get('full_name',''),'kind':'road'}} for r in roads)
    routes=map_routes(result['routes'],roads,json.loads((geography/'neighbourhoods.json').read_bytes()))
    window=yard_return_window(result)
    payload={'key':result['key'],'day':result.get('day','MONDAY'),'created':result['created_at'],'version':result['version'],'settings':result['settings'],'return_window':window,
        'status':result['status'],'streams':result['streams'],'routes':routes,'areas':result['work_areas'],
        'sites':result['sites'],'context':{'type':'FeatureCollection','features':context}}
    if result.get('pending_pickups'):
        payload['pending_pickups'] = result['pending_pickups']
    document=template.replace('COLLECTION_DAY',day_label(result.get('day','MONDAY')))
    notice='' if window['met'] else f'<p id="window-status" role="status"><strong>Return-window review only.</strong> No complete plan met the {window["earliest"]}–{window["latest"]} yard-return window.</p>'
    if result['settings'].get('territory_policy')=='whole_sections':
        outside=sum(v['early']+v['late'] for v in window['streams'].values())
        notice=(f'<p id="window-status" role="status"><strong>Community routes.</strong> '
                f'{outside} truck days outside the {window["earliest"]}–{window["latest"]} yard-return target. '
                'Pickup points show which truck serves each frontage. Outlines show the planning boundaries.</p>')
    if result['settings'].get('territory_policy')=='productive_blocks':
        early=sum(v['early'] for v in window['streams'].values())
        late=sum(v['late'] for v in window['streams'].values())
        notice=(f'<p id="window-status" role="status"><strong>Truck workload and return times.</strong> '
                f'{early} truck days return before {window["earliest"]} and {late} after {window["latest"]}. '
                'Pickup points identify the truck serving each block.</p>')
    if result.get('pending_pickups'):
        notice += '<details id="pending-pickups"><summary>Pending pickups (' + str(len(result['pending_pickups'])) + ')</summary><div></div></details>'
    document=document.replace('<!-- RETURN_WINDOW_NOTICE -->',notice)
    document=document.replace('/* LEAFLET_CSS */',(assets/'leaflet.css').read_text(encoding='utf-8'))
    leaflet=(assets/'leaflet.js').read_text(encoding='utf-8').replace('//# sourceMappingURL=leaflet.js.map','')
    document=document.replace('/* LEAFLET_JS */',leaflet)
    # Uploaded strings never become executable markup or close this data block.
    document=document.replace('"ROUTING_DATA"',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    content=document.encode('utf-8')
    # A preview and a download can generate the same map concurrently.
    # Stage in the cache directory so the published file inherits its permissions.
    temporary = cached.with_name(f'.{cached.name}.{uuid.uuid4().hex}.tmp')
    try:
        temporary.write_bytes(content)
        temporary.replace(cached)
    finally:
        temporary.unlink(missing_ok=True)
    return content
