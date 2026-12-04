from types import SimpleNamespace

import pytest
from shapely.geometry import box, mapping

from routing_app import api
from routing_app.maps import address_street_label, map_routes


@pytest.mark.parametrize(('address', 'label'), [
    ('3-120 MAIN ROAD', 'Main Rd'), ('120 1/2 MAIN RD UNIT 4', 'Main Rd'),
    ('120A Main Road #2', 'Main Rd'), ('Main Road', 'Main Rd'),
    ('12 New Crescent', 'New Crescent'), ('ROW-000008', None),
])
def test_address_street_uses_civic_address_and_city_spelling(address, label):
    assert address_street_label(address, {'main rd': 'Main Rd'}) == label


def test_collection_location_and_shared_work_area_do_not_determine_address_neighbourhood():
    first = {'AddressId': '001', 'Address': '10 MAIN ROAD', 'Section': 'A', 'WorkArea': 'A-ASL',
             'Load': 1, 'Sequence': 1, 'Longitude': 1, 'Latitude': 1, 'PickupLongitude': 3,
             'PickupLatitude': 1, 'PickupRoad': 'Side Lane', 'TravelBearing': 0,
             'EstimatedServiceTime': '08:00', 'AccessIssues': ''}
    # Older routes may lack a pickup-road name. Both loads are in one work area.
    second = {**first, 'AddressId': '002', 'Sequence': 2, 'Longitude': 3, 'Load': 2}
    del second['PickupRoad']
    shared_edge = {**second, 'AddressId': '003', 'Longitude': 2}
    no_name = {**second, 'AddressId': 'ROW-000004', 'Address': 'ROW-000004', 'Longitude': 10}
    areas = [{'name': n, 'location': mapping(box(x, 0, x + 2, 2))} for n, x in [('West', 0), ('East', 2)]]
    stops = map_routes([{'stops': [first, second, shared_edge, no_name]}], [{'full_name': 'Main Rd'}], areas)[0]['stops']
    assert [(s['AddressId'], s['AddressStreet'], s['Neighbourhood']) for s in stops] == [
        ('001', 'Main Rd', 'West'), ('002', 'Main Rd', 'East'), ('003', 'Main Rd', None),
        ('ROW-000004', None, None)]
    assert stops[0]['PickupRoad'] == 'Side Lane' and stops[1]['PickupRoad'] is None


def test_standalone_download_renders_only_the_requested_saved_map(monkeypatch, tmp_path):
    result = {'key': 'older', 'day': 'WEDNESDAY', 'routes': [{'stream':'garbage','return':'15:30'}]}
    host = SimpleNamespace(CACHE=tmp_path, STATE={})
    monkeypatch.setattr(api, 'load', lambda cache, key: result)
    monkeypatch.setattr(api, 'truck_map', lambda saved: b'updated map' if saved is result else None)
    handler = SimpleNamespace(reply=lambda data, **headers: (data, headers))
    data, headers = api.get(handler, host, '/api/routing/download', {'key': ['older'], 'kind': ['maps']})
    assert data == b'updated map'
    assert headers['filename'] == 'Wednesday_truck_route_maps.html' and headers['offline_document']
