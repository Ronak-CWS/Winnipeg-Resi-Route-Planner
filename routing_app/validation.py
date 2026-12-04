"""Checks shared by truck routing, the app and downloadable results."""
from math import isfinite

from .settings import DEFAULTS, clock_seconds


def partition_failure(partition):
    if partition.get('status')!='FAILED':return None
    errors=[str(f['message']) for f in partition.get('findings',[])
        if f.get('severity')=='error' and f.get('message')]
    detail='; '.join(errors[:3]) or 'Review the failed geometry and ownership checks.'
    day=partition.get('day','Collection day').title()
    return f'{day} service areas failed validation: {detail} Open Service areas > Checks before generating truck routes.'


def yard_return_window(result):
    """Check every selected stream using its actual 90% yard arrival, before post-trip work."""
    cfg = result.get('settings', {})
    earliest = cfg.get('earliest_return', DEFAULTS['earliest_return'])
    latest = cfg.get('latest_return', DEFAULTS['latest_return'])
    lower, upper = clock_seconds(earliest), clock_seconds(latest)
    streams = {s: {'trucks': 0, 'early': 0, 'late': 0, 'unverified': 0}
               for s in cfg.get('streams', result.get('streams', {}))}
    for route in result.get('routes', []):
        counts = streams.setdefault(route['stream'], {'trucks': 0, 'early': 0, 'late': 0, 'unverified': 0})
        counts['trucks'] += 1
        arrival = route.get('yard_arrival_seconds')
        if arrival is None and route.get('elapsed_seconds') is not None and route.get('start'):
            # Older saves include work at the yard in elapsed_seconds.
            arrival = clock_seconds(route['start']) + route['elapsed_seconds'] - 60 * cfg.get('posttrip_minutes', 0)
        if arrival is not None and isfinite(arrival):
            counts['early'] += arrival < lower
            counts['late'] += arrival > upper
        elif route.get('early_seconds', 0) > 0 or route.get('late_seconds', 0) > 0:
            counts['early'] += route.get('early_seconds', 0) > 0
            counts['late'] += route.get('late_seconds', 0) > 0
        elif route.get('return'):
            # A rounded legacy clock strictly inside the window is sufficient.
            # The two endpoint minutes need the original seconds to certify them.
            printed = clock_seconds(route['return']) - 60 * cfg.get('posttrip_minutes', 0)
            counts['early'] += printed < lower
            counts['late'] += printed > upper
            counts['unverified'] += printed in (lower, upper)
        else:
            counts['unverified'] += 1
    met = bool(streams) and all(c['trucks'] and not (c['early'] or c['late'] or c['unverified'])
                                for c in streams.values())
    return {'earliest': earliest, 'latest': latest, 'met': met, 'streams': streams}
