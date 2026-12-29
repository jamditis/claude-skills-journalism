# ESM import maps

An import map lets a browser resolve `import x from 'lodash-es'` without a bundler. Chrome 89, Safari 16.4, and Firefox 108 were the first versions with support.

```html
<script type="importmap" nonce="{{CSP_NONCE}}">
{
  "imports": {
    "@app/runtime": "/vendor/react-runtime-19.3.1.mjs",
    "lodash-es": "/vendor/lodash-es-4.18.1.mjs",
    "@my-app/": "/src/"
  }
}
</script>
```

- The trailing `/` form lets you import any file under that local prefix.
- Put the map before the first module script or `modulepreload` link.
- Browsers accept only an inline map. `script-src 'self'` alone blocks it, so add a nonce for each response, or the hash of the exact block (`'sha256-…'`) on a static host. The browser console prints the hash that it expected.

A static site can avoid that work. Put the version in one file, and import from there:

```javascript
// js/runtime.js
export * from '/vendor/react-runtime-19.3.1.mjs';
```

An import map can also hold an `integrity` section with a hash for each module URL (Chrome 127, Safari 18, Firefox 138). Older browsers ignore it. Prefer local, lockfile-verified files over a remote module graph.
