# Vendored template runtime

The flowchart and slide-deck templates load `mermaid-11.17.2.min.js`. It is the unmodified browser build from the `mermaid` npm package, committed so a copied template does not depend on a CDN.

It is a classic script, not a module, on purpose. Browsers block module imports in a page opened from disk (`file://`), and that is how most generated pages are opened.

Rebuild from the exact package:

```bash
npm install --save-exact mermaid@11.17.2
cp node_modules/mermaid/dist/mermaid.min.js \
  visual-explainer/templates/vendor/mermaid-11.17.2.min.js
(cd visual-explainer/templates/vendor && sha256sum -c SHA256SUMS)
```

Mermaid's MIT license is in `MERMAID-LICENSE`. Notices for the code bundled into Mermaid are inside the script.

Do not use 11.16.0 or earlier in the 11.x line: 11.16.1 fixed five published security advisories. Mermaid 12 and later change the default layout and colors, so test both templates before moving to them.
