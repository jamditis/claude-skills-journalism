# React from a local bundle

## Page

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Archive explorer</title>
  <link rel="stylesheet" href="index.css">
  <link rel="modulepreload" href="vendor/react-runtime-19.3.1.mjs">
</head>
<body>
  <div id="root"></div>
  <script type="module" src="js/index.js"></script>
</body>
</html>
```

`index.css` is the committed output of the Tailwind CLI. Host web fonts with the site too, so that `font-src 'self'` is enough and readers' addresses do not go to a font provider.

## Components with htm

htm uses template literals instead of JSX, so there is nothing to compile.

```javascript
// js/index.js
import { React, createRoot, htm } from '../vendor/react-runtime-19.3.1.mjs';

const { useEffect, useState } = React;
const html = htm.bind(React.createElement);

function App() {
  const [records, setRecords] = useState(null);
  const [failed, setFailed] = useState(false);
  const [search, setSearch] = useState('');

  useEffect(() => {
    fetch(new URL('../data/archive-data.json', import.meta.url))
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((data) => setRecords(data.records))
      .catch(() => setFailed(true));
  }, []);

  if (failed) return html`<p role="alert">Couldn't load the archive. Try again later.</p>`;
  if (!records) return html`<p role="status">Loading the archive…</p>`;

  const query = search.trim().toLowerCase();
  const matches = records.filter((r) => r.title.toLowerCase().includes(query));

  return html`
    <main className="mx-auto max-w-5xl p-4">
      <h1 className="text-2xl font-bold">Archive explorer</h1>
      <label className="mt-4 block">
        Search titles
        <input type="search" value=${search}
          onChange=${(e) => setSearch(e.target.value)}
          className="mt-1 w-full rounded border p-2" />
      </label>
      <p role="status">${matches.length} records</p>
      <ul className="grid gap-4 md:grid-cols-2">
        ${matches.map((record) => html`<${RecordCard} key=${record.id} record=${record} />`)}
      </ul>
    </main>
  `;
}

function RecordCard({ record }) {
  return html`
    <li className="rounded-lg border p-4">
      <h2 className="text-lg">${record.title}</h2>
      <p className="text-sm">${record.publication_date}</p>
      <p>${record.summary}</p>
    </li>
  `;
}

createRoot(document.getElementById('root')).render(html`<${App} />`);
```

htm passes attributes to React unchanged. Write `className`, not `class`.

React escapes text, but not URLs. Accept only `https:` before you put a data value in `href`.

## Cache data in localStorage

```javascript
const CACHE_TTL = 60 * 60 * 1000; // 1 hour

function readCache(key) {
  try {
    return JSON.parse(localStorage.getItem(key));
  } catch {
    return null;
  }
}

export async function fetchWithCache(url, key) {
  const cached = readCache(key);
  if (cached && Date.now() - cached.timestamp < CACHE_TTL) return { ...cached, stale: false };

  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const fresh = { data: await response.json(), timestamp: Date.now() };
    try {
      localStorage.setItem(key, JSON.stringify(fresh));
    } catch {
      // Storage is full or blocked; continue without a cache
    }
    return { ...fresh, stale: false };
  } catch (error) {
    if (cached) return { ...cached, stale: true };
    throw error;
  }
}
```

The result is `{ data, timestamp, stale }`. When `stale` is true, the download failed and the data is over an hour old: show its age from `timestamp`.

`localStorage` holds about 5 MB for each origin, and every script on the origin can read it. Use the HTTP cache or the Cache API for large files, and never store private data.
