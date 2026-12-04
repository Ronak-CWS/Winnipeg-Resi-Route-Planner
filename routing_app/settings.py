"""One validated operating record shared by the form, solver and exports."""
from copy import deepcopy
import math
from partition_app.inputs import InputError
from .equipment import STREAMS, TYPES


DEFAULTS = {
    "streams": ["garbage", "recycling"],
    "territory_policy": "productive_blocks",
    "workload_target": {"ASL":1300, "RL":1400},
    "facility_options": None,
    "crew_start": "06:15", "pretrip_minutes": 15, "break_minutes": 30,
    "unpaid_lunch_minutes": 0, "posttrip_minutes": 0, "fueling_minutes": 0,
    "preferred_paid_hours": 8, "earliest_return":"15:00", "preferred_return":"16:00", "latest_return": "17:00",
    "minimum_paid_hours":4,
    "general_speed_factor": .95, "active_speed_factor": .855,
    "reversal_seconds": 30, "reversal_sensitivity_seconds": 60,
    "search_seconds_per_section": 12, "fleet_search_seconds": 120,
    "local_solver_workers": 4,
    "fleet_solver_workers": 1,
    "section_order_limit": 4, "connection_refinement_limit": 2,
    "table_locations": 800, "available_trucks_comparison": 45,
    "garbage_trucks_comparison":17, "recycling_trucks_comparison":12,
    "yard": {"name": "385 Eagle Drive", "address": "385 Eagle Drive, Rosser / Winnipeg",
             "lat": 49.936144, "lon": -97.2318821,
             "coordinate_source": "Mapped access for the user-supplied yard"},
    "garbage": {"name": "Garbage", "equipment": "Address PickupType", "capacity": 615,
                "capacity_low": 580, "capacity_high": 650, "capacity_tolerance_percent": 0, "payload_tonnes": 9,
                "truck_load_limits": {"ASL": None, "RL": 700}, "planned_loads": 2,
                "daily_capacity": {"ASL": {"preferred_min": None, "maximum": 1370},
                                   "RL": {"preferred_min": 1350, "maximum": 1450}},
                "pickup_seconds":12.5,"pickup_seconds_low":10,"pickup_seconds_high":15,
                "observed_pickups_per_minute_low":3,"observed_pickups_per_minute_high":3.5,
                "active_collection_pickups_per_minute":3.25,"use_observed_collection_pace":True,
                "kg_per_pickup": None,
                "receiver": {"name": "Brady Landfill", "address": "1777 Brady Road",
                             "lat": 49.75777887724071, "lon": -97.21293184399106,
                             "opens": "06:00", "closes": "18:00", "onsite_minutes": 15,
                             "coordinate_source": "Frozen City address point and mapped facility access",
                             "summer_opens": "05:00", "summer_closes": "19:00"}},
    "recycling": {"name": "Recycling", "equipment": "Address PickupType", "capacity": 1300,
                  "capacity_low": 1200, "capacity_high": 1350, "capacity_tolerance_percent": 2,
                  "truck_load_limits": {"ASL": None, "RL": None}, "planned_loads": 1,
                  "daily_capacity": {"ASL": {"preferred_min": None, "maximum": 1300},
                                     "RL": {"preferred_min": None, "maximum": 1400}},
                  "pickup_seconds":8.5,"pickup_seconds_low":7,"pickup_seconds_high":10,
                  "use_observed_collection_pace":False,
                  "receiver": {"name": "Canada Fibers / GFL MRF", "address": "335 Mazenod Road",
                               "lat": 49.87533514341649, "lon": -97.04855126235479,
                               "opens": "06:00", "closes": "18:00", "onsite_minutes": 15,
                               "coordinate_source": "Frozen City address point and mapped facility access"}},
    "organics": {"name": "Organics", "equipment": "Address PickupType",
                 "truck_load_limits": {"ASL": None, "RL": None},
                 "daily_capacity": {"ASL": {"preferred_min": None, "maximum": None},
                                    "RL": {"preferred_min": None, "maximum": None}},
                 "planned_loads": None, "pickup_seconds": None,
                 "use_observed_collection_pace": False, "receiver": None},
    "collection_access": "address_pickup_side", "collection_side": "right",
    "pickups_per_address_per_stream": 1, "preserve_planning_sections": True,
    "allow_shared_overlong_sections": True,
    "final_unload_required": True, "loads_per_truck": "optimized",
    "reference_loads_per_truck": 2,
    "objective":"trucks_then_paid_time",
    "load_underfill_seconds_per_pickup":1.,
    "minimum_dump_fill_percent":60,
    "dump_shortfall_seconds_per_pickup":30.,
    "overflow_seconds_per_pickup":30.,
}


def stream_settings(config,stream):
    return {**config,**config[stream]}


def stream_load_ceiling(cfg):
    normal = cfg['capacity_high']
    return normal + math.floor(normal * cfg.get('capacity_tolerance_percent', 0) / 100 + 1e-9)


def load_limits(config, stream, equipment=None):
    """Return the fill reference and hard pickups per load for this truck."""
    cfg = config[stream]
    # Full-set-out replay keeps the truck but drops the 90% planning mode.
    kind = equipment or cfg.get('equipment')
    truck_limit = cfg.get('truck_load_limits', {}).get(kind)
    if stream == 'organics':
        if truck_limit is None:
            raise InputError(f"Enter the organics {kind} pickups per load in Operating parameters.")
        return truck_limit, truck_limit
    maximum = stream_load_ceiling(cfg)
    normal = cfg['capacity_high']
    if stream == 'garbage' and kind == 'RL' and truck_limit is not None:
        normal = maximum = truck_limit
    elif truck_limit is not None:
        maximum = min(maximum, truck_limit)
    if stream=='garbage' and cfg.get('kg_per_pickup'):
        maximum = min(maximum, math.floor(cfg['payload_tonnes'] * 1000 / cfg['kg_per_pickup']))
    return min(normal, maximum), maximum


def clock_seconds(value):
    try:
        h, m = map(int, value.split(":"))
        if not 0 <= h < 24 or not 0 <= m < 60:
            raise ValueError()
        return h * 3600 + m * 60
    except (ValueError, AttributeError):
        raise InputError("Times must use HH:MM on the same working day.")


def clock_label(seconds):
    minutes = round(seconds / 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def settings(payload=None):
    result = deepcopy(DEFAULTS)
    payload=deepcopy(payload or {})
    # Pre-capacity profiles stored null for "use the stream limit". Upgrade
    # the old standard 650 to the approved RL 700, preserving custom choices.
    previous_garbage = payload.get('garbage', {})
    if isinstance(previous_garbage, dict) and 'daily_capacity' not in previous_garbage:
        limits = previous_garbage.get('truck_load_limits', {})
        if isinstance(limits, dict) and limits.get('RL') is None:
            standard = previous_garbage.get('capacity_high', 650) == 650
            if 'RL' in limits or not standard:
                previous_garbage.setdefault('truck_load_limits', {})['RL'] = 700 if standard else None
    if payload.get('collection_access')=='curbside':
        payload['collection_access']='address_pickup_side'
    # Retire the previous ownership rule. The user's later instruction permits
    # clean work-area sharing while keeping the planning geography unchanged.
    payload.pop('preserve_whole_sections',None)
    for key in ['pickup_seconds','pickup_seconds_low','pickup_seconds_high','observed_pickups_per_minute_low',
                'observed_pickups_per_minute_high','active_collection_pickups_per_minute','use_observed_collection_pace']:
        if key in payload:payload.setdefault('garbage',{})[key]=payload.pop(key)
    def merge(dest, update):
        if not isinstance(update, dict):
            raise InputError("Routing settings must be an object.")
        for k, v in update.items():
            if k not in dest:
                raise InputError(f"Unknown routing setting: {k}")
            if isinstance(dest[k], dict):
                merge(dest[k], v)
            else:
                dest[k] = v
    merge(result, payload or {})
    if result['territory_policy'] not in ('productive_blocks','whole_sections', 'return_window'):
        raise InputError('Choose a valid truck territory priority.')
    for stream in STREAMS:
        result[stream]['equipment']='Address PickupType'
    streams=result['streams']
    if (not isinstance(streams,list) or not streams or
            any(s not in STREAMS for s in streams) or len(set(streams))!=len(streams)):
        raise InputError('Select one or more collection streams: Garbage, Recycling or Organics.')
    result['streams']=[s for s in STREAMS if s in streams]
    from .facilities import normalize
    normalize(result)
    # Historical scenarios without a preferred window keep their original
    # earliest return; loading them must not silently tighten their constraints.
    if 'preferred_return' not in payload and ('earliest_return' in payload or 'latest_return' in payload):
        result['preferred_return']=result['earliest_return']
    def number(obj, key, lo, hi, integer=False, nullable=False):
        v = obj[key]
        if nullable and v is None:
            return
        if isinstance(v, bool) or not isinstance(v, (float, int)) or not math.isfinite(v) or not lo <= v <= hi or (integer and int(v) != v):
            raise InputError(f"{key.replace('_', ' ')} must be {'a whole number ' if integer else ''}between {lo} and {hi}.")
    for k in ["pretrip_minutes", "break_minutes", "unpaid_lunch_minutes", "posttrip_minutes", "fueling_minutes"]:
        number(result, k, 0, 180)
    for stream in ['garbage','recycling']:
        for k in ['pickup_seconds','pickup_seconds_low','pickup_seconds_high']:number(result[stream],k,1,300)
        if result[stream]['pickup_seconds_low'] > result[stream]['pickup_seconds_high']:
            raise InputError(f'{stream.title()} fast pickup sensitivity must be at or below slow pickup sensitivity.')
        if not isinstance(result[stream]['use_observed_collection_pace'],bool):
            raise InputError('Use observed collection pace must be true or false.')
    for stream in ('recycling', 'organics'):
        if result[stream]['use_observed_collection_pace'] is not False:
            raise InputError(f'{stream.title()} uses stationary pickup time plus measured driving.')
    number(result['organics'], 'pickup_seconds', 1, 300, nullable=True)
    garbage=result['garbage']
    for k in ['observed_pickups_per_minute_low','observed_pickups_per_minute_high','active_collection_pickups_per_minute']:
        number(garbage,k,.1,20)
    if garbage['observed_pickups_per_minute_low'] > garbage['observed_pickups_per_minute_high']:
        raise InputError('Garbage pace sensitivity minimum must be at or below its maximum.')
    number(result, "preferred_paid_hours", 1, 16)
    number(result,'minimum_paid_hours',0,16)
    for k in ["general_speed_factor", "active_speed_factor"]:
        number(result, k, .2, 1.5)
    for k in ["reversal_seconds", "reversal_sensitivity_seconds"]:
        number(result, k, 0, 300)
    number(result, "search_seconds_per_section", 1, 120, True)
    number(result, "fleet_search_seconds", 1, 300, True)
    number(result, "local_solver_workers", 1, 4, True)
    number(result, "fleet_solver_workers", 1, 3, True)
    number(result, "section_order_limit", 2, 8, True)
    number(result, "connection_refinement_limit", 0, 4, True)
    number(result, "table_locations", 20, 5000, True)
    number(result, "available_trucks_comparison", 1, 500, True)
    for stream in ['garbage','recycling']:
        number(result, stream+'_trucks_comparison', 1, 500, True)
    number(result,'load_underfill_seconds_per_pickup',0,30)
    number(result,'minimum_dump_fill_percent',0,100)
    number(result,'dump_shortfall_seconds_per_pickup',0,300)
    number(result,'overflow_seconds_per_pickup',0,300)
    start = clock_seconds(result["crew_start"])
    end = clock_seconds(result["latest_return"])
    if not start < clock_seconds(result['earliest_return']) < end:
        raise InputError('Earliest return must be between crew start and latest return.')
    if not clock_seconds(result['earliest_return']) <= clock_seconds(result['preferred_return']) <= end:
        raise InputError('Preferred return must be between earliest and latest return.')
    if start + result["pretrip_minutes"] * 60 >= end:
        raise InputError("Latest return must be after crew start and pretrip.")
    sites = [result["yard"], result['garbage']['receiver'], result['recycling']['receiver']]
    if result['organics']['receiver'] is not None:
        site = result['organics']['receiver']
        required = {'name','address','lat','lon','opens','closes','onsite_minutes','coordinate_source'}
        if not isinstance(site, dict) or not required <= site.keys():
            raise InputError('Enter the organics receiving site, coordinates, hours and onsite minutes.')
        sites.append(site)
    for site in sites:
        number(site, "lat", 49.23, 50.53)
        number(site, "lon", -98.25, -96.20)
        for k in ["name", "address", "coordinate_source"]:
            if not isinstance(site[k], str) or not 1 <= len(site[k]) <= 400:
                raise InputError(f"A valid facility {k} is required.")
        if "opens" in site:
            if clock_seconds(site["opens"]) >= clock_seconds(site["closes"]):
                raise InputError("Receiver closing time must be after opening time.")
            number(site, "onsite_minutes", 0, 180)
    for kind in TYPES:
        number(result['workload_target'],kind,1,10000,True)
    for stream in ["garbage", "recycling"]:
        cfg = result[stream]
        # The stream limits confirmed by operations also apply to both truck types.
        number(cfg, 'capacity_tolerance_percent', 0, DEFAULTS[stream]['capacity_tolerance_percent'])
        for k in ["capacity", "capacity_low", "capacity_high"]:
            number(cfg, k, 1, DEFAULTS[stream]['capacity_high'], True)
        if not cfg["capacity_low"] <= cfg["capacity"] <= cfg["capacity_high"]:
            raise InputError(f"{stream.title()} capacity must be inside its supplied capacity range.")
    for stream in STREAMS:
        cfg = result[stream]
        number(cfg, 'planned_loads', 1, 10000, integer=True, nullable=stream=='organics')
        if cfg['planned_loads'] is not None:
            cfg['planned_loads'] = int(cfg['planned_loads'])
        for kind in TYPES:
            bounds = cfg['daily_capacity'][kind]
            for key in ('maximum', 'preferred_min'):
                number(bounds, key, 1, 10000, integer=True, nullable=stream=='organics' or key=='preferred_min')
                if bounds[key] is not None:
                    bounds[key] = int(bounds[key])
            if bounds['preferred_min'] is not None and bounds['maximum'] is not None and bounds['preferred_min'] > bounds['maximum']:
                raise InputError(f"{stream.title()} {kind} preferred daily minimum exceeds its daily maximum.")
            limit = cfg['truck_load_limits'][kind]
            if limit is None:
                continue
            ceiling = (10000 if stream == 'organics' else
                       710 if stream == 'garbage' and kind == 'RL' else stream_load_ceiling(cfg))
            if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not 1 <= limit <= ceiling or int(limit) != limit:
                raise InputError(f"{stream.title()} {kind} load limit must be a whole number from 1 to {ceiling}, or blank to use the stream limit.")
            cfg['truck_load_limits'][kind] = int(limit)
    number(result["garbage"], "kg_per_pickup", .01, 500, nullable=True)
    number(result["garbage"], "payload_tonnes", .1, 100)
    for k in ["collection_access", "collection_side", "pickups_per_address_per_stream", "preserve_planning_sections", "allow_shared_overlong_sections", "final_unload_required", "loads_per_truck","objective"]:
        if result[k] != DEFAULTS[k]:
            raise InputError(f"This routing version requires {k.replace('_', ' ')} = {DEFAULTS[k]}.")
    return result


def require_routable(config, points):
    if 'organics' not in config['streams']:
        return
    cfg = config['organics']
    missing = []
    for kind in sorted({point.get('pickup_type') for point in points} & set(TYPES)):
        if cfg['daily_capacity'][kind]['maximum'] is None:
            missing.append(f'{kind} daily maximum')
        if cfg['truck_load_limits'][kind] is None:
            missing.append(f'{kind} pickups per load')
    for field, label in [('planned_loads', 'loads per day'), ('pickup_seconds', 'seconds per pickup'), ('receiver', 'receiving site')]:
        if cfg[field] is None:
            missing.append(label)
    if missing:
        raise InputError('To generate organics routes, enter ' + ', '.join(missing) + ' in Operating parameters.')
