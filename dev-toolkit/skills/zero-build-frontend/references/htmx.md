# htmx 2

htmx adds requests to plain HTML through `hx-*` attributes. The server returns HTML fragments, and htmx swaps them into the page.

```html
<script defer src="/vendor/htmx-2.0.11.min.js"></script>

<!-- Send a POST request and put the response in #result -->
<button hx-post="/api/clicked" hx-target="#result">Click me</button>
<div id="result" aria-live="polite"></div>

<!-- Search while the reader types -->
<label for="q">Search</label>
<input type="search" id="q" name="q"
       hx-get="/api/search"
       hx-trigger="input changed delay:300ms"
       hx-target="#results">
<div id="results"></div>

<!-- Load the next page when this element scrolls into view -->
<div hx-get="/api/items?page=2" hx-trigger="revealed" hx-swap="outerHTML">Loading…</div>
```

## Security

- Escape all user content in the fragments that the server returns. htmx inserts them as HTML.
- Check permission and a CSRF token on every endpoint. Send the token with `hx-headers`, or in a hidden form field.
- Under a strict CSP, set these options. The first turns off features that need `unsafe-eval`; the second stops htmx from adding an inline style element.

```html
<meta name="htmx-config" content='{"allowEval": false, "includeIndicatorStyles": false}'>
```

## Versions

Use 2.x unless the project has decided otherwise. htmx 4 is released, but the maintainers keep it under the `next` tag on npm until some point in 2027. It renames attributes, events, and parts of the JavaScript API, so read [what changed](https://four.htmx.org/docs/whats-new-in-htmx-4/) before you move a project.
