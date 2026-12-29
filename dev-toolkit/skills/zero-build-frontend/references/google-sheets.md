# Google Sheets as a data source

A published sheet is **public**. Anyone with the page can read every column of it, including columns that the page does not show. Use a separate sheet that holds only the public fields.

Publish it with File > Share > Publish to web, and choose one sheet and CSV. Changes can take a few minutes to appear.

```html
<script defer src="/vendor/papaparse-5.7.2.min.js"></script>
<script type="module" src="js/app.js"></script>
```

```javascript
const SHEET_URL = 'https://docs.google.com/spreadsheets/d/e/PUBLISHED_ID/pub?gid=0&single=true&output=csv';
const REQUIRED_COLUMNS = ['id', 'name', 'county'];

export async function loadSheet() {
  const response = await fetch(SHEET_URL);
  if (!response.ok) throw new Error(`Sheet request failed: HTTP ${response.status}`);

  const { data, meta, errors } = Papa.parse(await response.text(), {
    header: true,
    skipEmptyLines: true,
    transformHeader: (h) => h.trim().toLowerCase().replace(/\s+/g, '_')
  });

  const missing = REQUIRED_COLUMNS.filter((column) => !meta.fields.includes(column));
  if (missing.length) throw new Error(`Missing columns: ${missing.join(', ')}`);
  if (errors.length) console.warn('CSV rows with problems:', errors);
  return data;
}
```

- The column check catches a renamed header, and also a sign-in page that Google returns instead of CSV.
- Every value is a string. Convert numbers and dates yourself, and check them.
- Allow `https://docs.google.com` and `https://*.googleusercontent.com` in the CSP's `connect-src`. Google redirects the request to the second one.
- Render cell values as text, not HTML. Anyone who can edit the sheet can put markup in it.

For a public page with steady traffic, copy the CSV into the site on a schedule. A Google outage or a bad edit then does not break the page.

## Keep the reader's own changes

Published CSV is read-only. Store local changes separately and merge them when you load the sheet:

```javascript
const STATE_KEY = 'volunteer-data-state';
const localState = JSON.parse(localStorage.getItem(STATE_KEY) ?? '{}');

export function mergeLocal(rows) {
  return rows.map((row) => ({ ...row, ...localState[row.id] }));
}

export function updateLocal(id, changes) {
  localState[id] = { ...localState[id], ...changes };
  localStorage.setItem(STATE_KEY, JSON.stringify(localState));
}
```

These changes stay in one browser. If several people must see them, the project needs a backend.
