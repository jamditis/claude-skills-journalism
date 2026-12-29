# Deployment

## Cache busting

Put a version in the file name or the query string, and change it with each release:

```html
<link rel="stylesheet" href="index.css?v=1.3.0">
<script type="module" src="js/index.js?v=1.3.0"></script>
```

- Cache versioned files for a long time: `Cache-Control: public, max-age=31536000, immutable`.
- Send `Cache-Control: no-cache` for the HTML, so that the browser checks for a new version on each visit.
- Do not use `Date.now()` as the version. It downloads every file again on every visit.
- A query string on the entry module does not reach the modules that it imports. Version those imports too, or let the server send `no-cache` for your own modules.

GitHub Pages does not let you set these headers. It caches every file for about 10 minutes, so a new release can take that long to appear.

## Subdirectory paths

Use relative URLs in the HTML. In JavaScript, resolve data files against the module, not the page address:

```javascript
// js/constants.js
export const DATA_URL = new URL('../data/archive-data.json', import.meta.url);
```

This works at the domain root, under a GitHub Pages project path, and in a WordPress `wp-content` folder. A path that starts with `/`, such as `/vendor/...`, works only at the domain root.

```
wp-content/
└── archive-explorer/
    ├── index.html
    ├── index.css
    ├── js/
    ├── vendor/
    └── data/
        └── archive-data.json
```

Everything in the folder is public, including files that no page links to.

## Performance

- Split or paginate a large JSON file, and load only what the first view needs.
- Wait about 300ms after typing stops before you filter a long list or send a request.
- Use `content-visibility: auto` with `contain-intrinsic-size` on long lists. Virtualize a list only when that is not enough.
- Preload the local runtime: `<link rel="modulepreload" href="vendor/react-runtime-19.3.1.mjs">`.
