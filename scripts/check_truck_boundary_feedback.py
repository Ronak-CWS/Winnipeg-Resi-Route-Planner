"""Replay saved dispatch examples against two sets of offline garbage truck maps."""
import argparse
from collections import Counter
import json
from pathlib import Path


DAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday')
PICKUP_FIELDS = ('Address', 'PickupType', 'CollectionAccess', 'Latitude', 'Longitude',
                 'PickupRoad', 'PickupLatitude', 'PickupLongitude', 'TravelBearing',
                 'AccessBasis', 'AccessIssues', 'PickupOffsetM')


def read_map(folder, day):
    raw = (folder / f'{day}_garbage_truck_routes.html').read_bytes()
    start = raw.index(b'{', raw.index(b'<script id="data"'))
    return json.JSONDecoder().raw_decode(raw[start:].decode('utf-8'))[0]


def list_stops(routes):
    rows = {}
    for route in routes:
        for stop in route['stops']:
            ident = stop['AddressId']
            if ident in rows:
                raise ValueError(f'Duplicate AddressId {ident}')
            rows[ident] = (route['id'], route['equipment'], stop)
    return rows


def check_day(previous, current, cases):
    issues = []
    before = list_stops(previous['routes'])
    after = list_stops(current['routes'])
    if before.keys() != after.keys():
        issues.append(f'{len(before.keys()-after.keys())} lost and {len(after.keys()-before.keys())} added pickup IDs')
    changed_access = []
    for ident in before.keys() & after.keys():
        _, kind, a = before[ident]
        _, other_kind, b = after[ident]
        if kind != other_kind or any(a.get(f) != b.get(f) for f in PICKUP_FIELDS):
            changed_access.append(ident)
    if changed_access:
        issues.append(f'{len(changed_access)} pickup or equipment changes, including {sorted(changed_access)[:5]}')
    if previous.get('pending_pickups', []) != current.get('pending_pickups', []):
        issues.append('Pending pickup list changed')
    fleet = Counter(r['equipment'] for r in current['routes'])
    if fleet != Counter(r['equipment'] for r in previous['routes']):
        issues.append('Truck count by equipment changed')
    cfg = current['settings']['garbage']
    for route in current['routes']:
        loads = route['loads']
        if (len(loads) != cfg['planned_loads'] or not route['receiver_windows_met'] or
                route['addresses_passed'] > cfg['daily_capacity'][route['equipment']]['maximum'] or
                any(l['pickups'] > l['capacity'] or not l['minimum_fill_met'] or not l['unloaded'] for l in loads)):
            issues.append(f"{route['id']} failed its daily workload, load or disposal check")
    old_window = previous['return_window']['streams']['garbage']
    window = current['return_window']['streams']['garbage']
    if window['late'] > old_window['late'] or window['unverified']:
        issues.append('New late or unverified yard return')
    owners = {}
    tested = {}
    for case in cases:
        ids = set(case['address_ids'])
        if not ids or not ids <= after.keys():
            issues.append(f"{case['name']} has missing evidence IDs")
            continue
        represented = Counter(after[i][0] for i in ids)
        prior = Counter(before[i][0] for i in ids if i in before)
        tested[case['name']] = {'addresses':len(ids), 'owners':dict(represented), 'previous_owners':dict(prior)}
        if len(represented) != 1:
            difference = len(ids) - max(represented.values())
            if len(prior) > 1 and difference <= len(ids) - max(prior.values()):
                issues.append(f"{case['name']} is still split across trucks in the supplied baseline and candidate")
            else:
                issues.append(f"{case['name']} gained a new or larger interior split")
        if {after[i][1] for i in ids} != {case['equipment']}:
            issues.append(f"{case['name']} has the wrong pickup equipment")
        owners[case['name']] = set(represented)
    for case in cases:
        for other in case.get('separate_from', []):
            if other not in owners:
                issues.append(f'{other} has no verified example')
            elif owners.get(case['name'], set()) & owners[other]:
                issues.append(f"{case['name']} and {other} should have separate territories")
    return {'routes':dict(fleet), 'scheduled':len(after), 'pending':len(current.get('pending_pickups',[])),
            'early_before':old_window['early'], 'early':window['early'], 'late':window['late'],
            'examples':tested, 'issues':issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('examples', type=Path, help='Local JSON by weekday with name, equipment, address_ids and optional separate_from')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    cases = json.loads(args.examples.read_bytes())
    report = {}
    for day in DAYS:
        report[day] = check_day(read_map(args.baseline, day), read_map(args.candidate, day), cases.get(day, []))
        row = report[day]
        print(f"{day}: {row['scheduled']:,} routed, {len(row['examples'])} boundary checks, {len(row['issues'])} issues")
        for issue in row['issues']:
            print('  ' + issue)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2),encoding='utf-8')
    return int(any(r['issues'] for r in report.values()))


if __name__ == '__main__':
    raise SystemExit(main())
