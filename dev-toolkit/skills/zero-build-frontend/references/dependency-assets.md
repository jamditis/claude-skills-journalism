# Dependency assets

Measured in December 2026, minified and gzipped:

| Stack | Size | Good for |
|---|---|---|
| React 19, React DOM, and htm | about 70 KB | Interfaces with a lot of component state |
| htmx 2 | about 17 KB | Pages whose state lives on the server |
| Alpine 3 (CSP build) | about 24 KB | Mostly static pages with small interactions |

## Prepare the assets once

"Zero-build" means that the deployed site does not compile code. It does not mean loading executable code from a third-party CDN on every visit. Install exact versions, commit the lockfile, create the browser files once, and commit them with checksums. Then serve them under a CSP such as `script-src 'self'`.

Install only what the project uses:

```bash
npm install --save-exact react@19.3.1 react-dom@19.3.1 htm@3.1.1 \
  lodash-es@4.18.1 htmx.org@2.0.11 @alpinejs/csp@3.17.6 \
  papaparse@5.7.2 \
  leaflet@1.9.4 leaflet.markercluster@2.0.0
npm install --save-dev --save-exact esbuild@0.28.2 \
  tailwindcss@4.3.5 @tailwindcss/cli@4.3.5
npx @tailwindcss/cli -i ./src/input.css -o ./public/index.css --minify
```

`src/input.css` needs one line for Tailwind 4: `@import "tailwindcss";`. On another machine or in CI, run `npm ci` to install the same versions from the lockfile.

Create one entry, so that React and React DOM share a runtime:

```javascript
// src/vendor-entry.js
export { default as React } from 'react';
export { createRoot } from 'react-dom/client';
export { default as htm } from 'htm';
```

Build or copy the files that you need, then record their hashes. Keep `--minify`: without it, esbuild bundles the development build of React, which is about five times larger and slower.

```bash
mkdir -p public/vendor
npx esbuild src/vendor-entry.js --bundle --minify --format=esm --platform=browser \
  --outfile=public/vendor/react-runtime-19.3.1.mjs
npx esbuild lodash-es --bundle --minify --format=esm --platform=browser \
  --outfile=public/vendor/lodash-es-4.18.1.mjs
cp node_modules/htmx.org/dist/htmx.min.js public/vendor/htmx-2.0.11.min.js
cp node_modules/@alpinejs/csp/dist/cdn.min.js public/vendor/alpine-csp-3.17.6.min.js
cp node_modules/papaparse/papaparse.min.js public/vendor/papaparse-5.7.2.min.js
cp node_modules/leaflet/dist/leaflet.js public/vendor/leaflet-1.9.4.js
cp node_modules/leaflet/dist/leaflet.css public/vendor/leaflet-1.9.4.css
cp -R node_modules/leaflet/dist/images public/vendor/images
cp node_modules/leaflet.markercluster/dist/leaflet.markercluster-global.js \
  public/vendor/leaflet.markercluster-2.0.0.js
cp node_modules/leaflet.markercluster/dist/MarkerCluster.Default.css \
  public/vendor/MarkerCluster.Default-2.0.0.css
find public/vendor -type f ! -name SHA256SUMS -print0 | sort -z | \
  xargs -0 sha256sum > public/vendor/SHA256SUMS
sha256sum -c public/vendor/SHA256SUMS
```

If macOS does not have `sha256sum`, use `shasum -a 256`.

These versions were current in December 2026. Before you start a new project, check `npm outdated` and the release notes. The full lodash bundle is about 36 KB gzipped, so export only the functions that you use, or use native methods.
