// Inlined into the downloaded HTML. All locations come from its saved plan and City reference.
let scopeStops = [], streetGroups = new Map(), neighbourhoodGroups = new Map(), focusedStreet = null;
const streetLabels = L.layerGroup().addTo(map);
const labelMeasure = document.createElement('canvas').getContext('2d');

function groupStops(stops, field) {
  const groups = new Map();
  for (const stop of stops) {
    const name = stop[field];
    if (!name) continue;
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(stop);
  }
  return new Map([...groups].sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0])));
}

function setStreetScope(stops) {
  scopeStops = stops;
  streetGroups = groupStops(stops, 'AddressStreet');
  neighbourhoodGroups = groupStops(stops, 'Neighbourhood');
  focusedStreet = null;
  scheduleStreetLabels();
}

function roadLabelAnchors(features) {
  const anchors = [];
  for (const {properties, geometry} of features) {
    if (properties.kind !== 'road' || !properties.name) continue;
    const parts = geometry.type === 'LineString' ? [geometry.coordinates] :
      geometry.type === 'MultiLineString' ? geometry.coordinates : [];
    for (const line of parts) {
      let longest = 0, anchor;
      // Use a point on the road, including two-vertex City segments.
      for (let i = 1; i < line.length; i++) {
        const [x, y] = line[i - 1], [a, b] = line[i];
        const span = ((a - x) * Math.cos(y * Math.PI / 180)) ** 2 + (b - y) ** 2;
        if (span > longest) {
          longest = span;
          anchor = L.latLng((y + b) / 2, (x + a) / 2);
        }
      }
      if (anchor) anchors.push({name: properties.name, anchor, line});
    }
  }
  return anchors;
}

const contextRoadLabels = roadLabelAnchors(D.context.features);
const roadPartsByName = new Map();
for (const {name, line} of contextRoadLabels) {
  if (!roadPartsByName.has(name)) roadPartsByName.set(name, []);
  roadPartsByName.get(name).push(line);
}

// Place a served street's text on its nearby mapped centreline. This position is
// only for the label. The original address point and inferred pickup road stay separate.
const streetAnchorCache = new WeakMap();
function streetLabelAnchor(stop) {
  if (streetAnchorCache.has(stop)) return streetAnchorCache.get(stop);
  const property = L.latLng(stop.Latitude, stop.Longitude);
  const projected = map.project(property, 17);
  let anchor = property, nearest = 100;
  for (const line of roadPartsByName.get(stop.AddressStreet) || []) {
    for (let i = 1; i < line.length; i++) {
      const a = map.project([line[i - 1][1], line[i - 1][0]], 17);
      const b = map.project([line[i][1], line[i][0]], 17);
      const candidate = map.unproject(L.LineUtil.closestPointOnSegment(projected, a, b), 17);
      const metres = map.distance(property, candidate);
      if (metres < nearest) {
        nearest = metres;
        anchor = candidate;
      }
    }
  }
  streetAnchorCache.set(stop, anchor);
  return anchor;
}

let labelFrame;
function scheduleStreetLabels() {
  cancelAnimationFrame(labelFrame);
  labelFrame = requestAnimationFrame(drawStreetLabels);
}
map.on('moveend resize', scheduleStreetLabels);

function drawStreetLabels() {
  streetLabels.clearLayers();
  const zoom = map.getZoom();
  labelKey.getContainer().hidden = !current || !$('show-labels').checked;
  if (!$('show-labels').checked || zoom === undefined) return;
  const bounds = map.getBounds(), size = map.getSize(), used = new Set();
  const origin = map.getContainer().getBoundingClientRect();
  const boxes = [...map.getContainer().querySelectorAll('.leaflet-control')].map(el => {
    const r = el.getBoundingClientRect();
    return [r.left - origin.left, r.top - origin.top, r.right - origin.left, r.bottom - origin.top];
  });

  function place(name, latlng, kind) {
    const area = kind === 'neighbourhood', context = kind === 'context';
    labelMeasure.font = context ? '11px system-ui' : (area ? '700 13px system-ui' : '650 12px system-ui');
    const width = Math.ceil(labelMeasure.measureText(name).width) + (area ? 22 : 12), height = area ? 25 : 20;
    const {x, y} = map.latLngToContainerPoint(latlng);
    const left = x - width / 2, top = y - height / 2, right = left + width, bottom = top + height;
    const gap = zoom <= 14 ? 10 : 4;
    if (left < 4 || top < 4 || right > size.x - 4 || bottom > size.y - 4 ||
        boxes.some(([l, t, r, b]) => left < r + gap && right > l - gap && top < b + gap && bottom > t - gap)) return false;
    L.marker(latlng, {pane: 'labels', interactive: false, keyboard: false, icon: L.divIcon({
      className: 'place-label ' + kind + '-label', html: escape(name), iconSize: [width, height]
    })}).addTo(streetLabels);
    boxes.push([left, top, right, bottom]);
    used.add(name);
    return true;
  }

  function labelGroup(name, stops, kind) {
    // Anchor labels to visible assigned properties, including streets that continue onto another truck.
    const visible = stops.filter(s => bounds.contains([s.Latitude, s.Longitude]));
    if (!visible.length) return;
    const centre = L.latLngBounds(visible.map(s => [s.Latitude, s.Longitude])).getCenter();
    const scale = Math.cos(centre.lat * Math.PI / 180);
    let nearest = visible[0], min = Infinity;
    for (const s of visible) {
      const distance = (s.Latitude - centre.lat) ** 2 + ((s.Longitude - centre.lng) * scale) ** 2;
      if (distance < min) { nearest = s; min = distance; }
    }
    for (const s of [nearest, visible[0], visible.at(-1), visible[Math.floor(visible.length / 2)]]) {
      const position = kind === 'neighbourhood' ? [s.Latitude, s.Longitude] : streetLabelAnchor(s);
      if (place(name, position, kind)) break;
    }
  }

  if (focusedStreet) labelGroup(focusedStreet, streetGroups.get(focusedStreet), 'focused');
  if (zoom <= 16) for (const [name, stops] of neighbourhoodGroups) labelGroup(name, stops, 'neighbourhood');
  if (current || zoom >= 14) {
    const maxStreets = zoom < 13 ? 4 : zoom < 15 ? 14 : 46;
    let count = 0;
    for (const [name, stops] of streetGroups) {
      if (used.has(name)) continue;
      labelGroup(name, stops, 'served');
      if (used.has(name) && ++count >= maxStreets) break;
    }
  }
  if (zoom >= 15) {
    for (const {name, anchor} of contextRoadLabels) {
      if (!used.has(name) && bounds.contains(anchor)) place(name, anchor, 'context');
      if (used.size >= 85) break;
    }
  }
}

function renderStreetDetail() {
  const total = scopeStops.length, unknownAreas = scopeStops.filter(s => !s.Neighbourhood).length;
  const unknownStreets = scopeStops.filter(s => !s.AddressStreet).length;
  const areas = [...neighbourhoodGroups.keys()];
  if (unknownAreas) areas.push('Neighbourhood unconfirmed (' + num(unknownAreas) + ')');
  const load = $('load').value === 'all' ? 'All loads' : 'Load ' + $('load').value;
  $('street-detail').innerHTML = `
    <h3>Neighbourhoods served</h3><p id="served-neighbourhoods">${escape(areas.join(' · ') || 'No assigned addresses')}</p>
    <h3>Streets served</h3><p id="street-count">${escape(load)} · ${num(streetGroups.size)} streets · ${num(total)} addresses</p>
    <input type="search" id="street-search" aria-label="Find a street served" placeholder="Find a street served">
    <div id="street-list" aria-label="Streets with assigned addresses"></div>
    <div id="street-focus" hidden><strong id="focused-name"></strong><button id="clear-street">Show all streets</button></div>
    ${unknownStreets ? '<p class="legend">Street unconfirmed for ' + num(unknownStreets) + ' addresses.</p>' : ''}`;
  const sortedStreets = [...streetGroups].sort(([a], [b]) => a.localeCompare(b));
  function listStreets() {
    const query = $('street-search').value.trim().toLowerCase();
    const matches = sortedStreets.filter(([name]) => name.toLowerCase().includes(query));
    $('street-list').innerHTML = matches.map(([name, stops]) =>
      `<button type="button" data-street="${escape(name)}" aria-pressed="${name === focusedStreet}"><span>${escape(name)}</span><small>${num(stops.length)} ${stops.length === 1 ? 'address' : 'addresses'}</small></button>`
    ).join('') || '<p>No matching streets.</p>';
  }
  $('street-search').oninput = listStreets;
  $('street-list').onclick = event => {
    const button = event.target.closest('button[data-street]');
    if (!button) return;
    focusedStreet = button.dataset.street;
    const count = streetGroups.get(focusedStreet).length;
    $('focused-name').textContent = focusedStreet + ' · ' + num(count) + (count === 1 ? ' address' : ' addresses');
    $('street-focus').hidden = false;
    for (const row of $('street-list').querySelectorAll('button')) row.setAttribute('aria-pressed', String(row === button));
    drawPickupPoints();
    stopList();
    map.closePopup();
    fitStops(streetGroups.get(focusedStreet), 18);
    scheduleStreetLabels();
  };
  $('clear-street').onclick = fitService;
  listStreets();
}

function clearStreetFocus() {
  if (!focusedStreet) return;
  focusedStreet = null;
  $('street-focus').hidden = true;
  $('street-search').value = '';
  $('street-search').oninput();
  map.closePopup();
  drawPickupPoints();
  stopList();
  scheduleStreetLabels();
}
