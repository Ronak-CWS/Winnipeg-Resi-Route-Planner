import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const road = (name, type, coordinates) => ({properties: {name, kind: 'road'}, geometry: {type, coordinates}});
const context = vm.createContext({
  D: {context: {features: [
    road('Main Rd', 'MultiLineString', [[[0, 0], [2, 0]], [[8, 4], [8, 6]]]),
    road('Side Lane', 'LineString', [[4, 2], [6, 2]]),
    road('', 'LineString', [[0, 0], [2, 0]])
  ]}},
  L: {layerGroup: () => ({addTo() {}}), latLng: (lat, lng) => [lat, lng]},
  document: {createElement: () => ({getContext() {}})},
  map: {on() {}}, requestAnimationFrame() {}, cancelAnimationFrame() {}
});
vm.runInContext(fs.readFileSync(new URL('../web/truck-street-detail.js', import.meta.url), 'utf8'), context);
const read = expr => JSON.parse(vm.runInContext('JSON.stringify(' + expr + ')', context));
assert.deepEqual(read('contextRoadLabels.map(({name, anchor}) => [name, anchor])'),
  [['Main Rd', [0, 1]], ['Main Rd', [5, 8]], ['Side Lane', [2, 5]]]);

const stops = [
  {AddressId: '01', AddressStreet: 'Main Rd', Neighbourhood: 'West', PickupRoad: 'Side Lane', Load: 1},
  {AddressId: '02', AddressStreet: 'Main Rd', Neighbourhood: 'East', PickupRoad: 'Main Rd', Load: 2},
  {AddressId: '03', AddressStreet: null, Neighbourhood: 'East', PickupRoad: 'Side Lane', Load: 2}
];
context.stops = stops;
vm.runInContext('setStreetScope(stops)', context);
assert.deepEqual(read('[...streetGroups.keys()]'), ['Main Rd']);
assert.equal(read('streetGroups.get("Main Rd").length'), 2);
vm.runInContext('focusedStreet = "Main Rd"; setStreetScope(stops.filter(s => s.Load === 2))', context);
assert.equal(read('focusedStreet'), null);
assert.deepEqual(read('[...neighbourhoodGroups.keys()]'), ['East']);
assert.deepEqual(read('streetGroups.get("Main Rd").map(s => s.AddressId)'), ['02']);
assert.equal(read('scopeStops.length'), 2);
