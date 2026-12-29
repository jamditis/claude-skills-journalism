# Leaflet maps

```html
<link rel="stylesheet" href="vendor/leaflet-1.9.4.css">
<link rel="stylesheet" href="vendor/MarkerCluster.Default-2.0.0.css">
<link rel="stylesheet" href="index.css">  <!-- #map { height: 85vh; } -->

<label for="year-filter">Year</label>
<select id="year-filter"><option value="">All years</option></select>
<p role="status"><span id="count">0</span> grantees</p>
<div id="map"></div>

<script defer src="vendor/leaflet-1.9.4.js"></script>
<script defer src="vendor/leaflet.markercluster-2.0.0.js"></script>
<script type="module" src="js/map.js"></script>
```

Leaflet 1.9.4 is the stable version. Leaflet 2 is in beta; it uses ES modules and constructors (`new Marker()`) instead of the global `L`. Marker cluster 2 works with both.

## Tiles

Every tile provider has terms, and most need a key. Check them before you publish:

- **CARTO:** raster tiles without a key have shown only an "API key required" notice since September 25, 2026. [Request a key](https://docs.carto.com/faqs/carto-basemaps) and restrict it to your site. It is free up to a monthly limit.
- **OpenStreetMap:** `tile.openstreetmap.org` needs no key, but its [usage policy](https://operations.osmfoundation.org/policies/tiles/) covers light use only. It blocks sites that hide the `Referer` header.

A map key is visible in the page. That is normal for this kind of key; the website restriction is what protects it. Keep the attribution visible, and add the tile host to the CSP's `img-src`.

## Map with clusters and a filter

```javascript
// js/map.js
const CARTO_KEY = 'YOUR_KEY';   // Restricted to this site in the CARTO dashboard

const map = L.map('map', { scrollWheelZoom: false }).setView([40.0583, -74.4057], 8);

L.tileLayer(`https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key=${CARTO_KEY}`, {
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>, &copy; <a href="https://carto.com/attribution/">CARTO</a>',
  subdomains: 'abcd',
  maxZoom: 20
}).addTo(map);

const clusters = L.markerClusterGroup({ showCoverageOnHover: false, maxClusterRadius: 50 });
map.addLayer(clusters);

const STATUS_CLASSES = { Active: 'pin-active', Completed: 'pin-completed', Pending: 'pin-pending' };

function createPopup(item) {
  const popup = document.createElement('div');
  const title = document.createElement('h2');
  title.textContent = item.name;
  const details = document.createElement('p');
  details.textContent = `${item.county} County, ${item.year}. Status: ${item.status}`;
  popup.append(title, details);

  if (URL.parse(item.website)?.protocol === 'https:') {
    const link = document.createElement('a');
    link.href = item.website;
    link.textContent = 'Visit website';
    popup.append(link);
  }
  return popup;
}

function render(items) {
  clusters.clearLayers();
  clusters.addLayers(items
    .filter((item) => Number.isFinite(item.lat) && Number.isFinite(item.lng))
    .map((item) => L.marker([item.lat, item.lng], {
      title: item.name,
      alt: item.name,
      icon: L.divIcon({ className: `pin ${STATUS_CLASSES[item.status] ?? ''}`, iconSize: [16, 16] })
    }).bindPopup(createPopup(item))));
  document.getElementById('count').textContent = items.length;
}

const response = await fetch(new URL('../data/grantees.json', import.meta.url));
if (!response.ok) throw new Error(`Data request failed: HTTP ${response.status}`);
const items = await response.json();

const yearFilter = document.getElementById('year-filter');
for (const year of [...new Set(items.map((item) => String(item.year)))].sort()) {
  yearFilter.append(new Option(year, year));
}
yearFilter.addEventListener('change', () => {
  render(items.filter((item) => !yearFilter.value || String(item.year) === yearFilter.value));
});

render(items);
```

```css
.pin { border: 2px solid white; border-radius: 50%; background: #0f7c85; }
.pin-completed { background: #666666; }
.pin-pending { background: #c22a0c; }
```

- Build popups with `textContent`. Leaflet inserts a popup string as HTML, so a name or a website field from the data can run script.
- Style markers with classes. An inline `style` attribute in marker HTML breaks under a CSP without `'unsafe-inline'`.
- Offer the same data as a list or table. A map of points is hard to use with a screen reader or a keyboard.
