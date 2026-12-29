# Modern CSS toolkit

First version of each browser with support, from the [MDN browser compatibility data](https://github.com/mdn/browser-compat-data) in December 2026. Check the feature's MDN page before you depend on a newer one, and compare it with the browsers that your readers use.

| Feature | Chrome and Edge | Safari | Firefox |
|---|---|---|---|
| Container size queries | 105 | 16 | 110 |
| `:has()` | 105 | 15.4 | 121 |
| Popover attribute | 114 | 17 | 125 |
| View transitions in one document | 111 | 18 | 144 |
| View transitions between documents | 126 | 18.2 | 162 |
| Scroll-driven animations | 115 | 26 | 159 |
| Anchor positioning | 125 | 26 | 147 |

The first three are safe for general use. Treat the last four as progressive enhancement: the page must work without them.

## Container queries

A component responds to **its container's** size, not the viewport's. The same card works in a 300px sidebar and a 900px column.

```css
.card-list {
  container: cards / inline-size;
}

@container cards (width >= 480px) {
  .card { display: grid; grid-template-columns: 120px 1fr; }
}
```

An element cannot query itself, so put `container` on the parent.

## `:has()`

Style a parent by what it contains, without toggling a class in JavaScript.

```css
.form-group:has(:user-invalid) {
  border-inline-start: 3px solid var(--color-danger);
}

article:has(> figure) {
  margin-block-end: 2rem;
}
```

## View transitions

The browser captures the old state, applies the change, then animates between the two.

```js
function navigate(newView) {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!document.startViewTransition || reduced) {
    renderView(newView);
    return;
  }
  document.startViewTransition(() => renderView(newView));
}
```

For full page loads on the same origin, both pages opt in with CSS and need no JavaScript:

```css
@media (prefers-reduced-motion: no-preference) {
  @view-transition { navigation: auto; }
}
```

## Scroll-driven animations

Drive an animation from the scroll position instead of time, for example in a reading progress bar.

```css
.read-progress { display: none; }

@supports (animation-timeline: scroll()) {
  .read-progress {
    display: block;
    position: fixed; inset: 0 0 auto; height: 3px;
    background: var(--color-primary);
    transform-origin: left;
    animation: fill linear;
    animation-timeline: scroll(root);
  }
}

@keyframes fill { from { transform: scaleX(0); } to { transform: scaleX(1); } }
```

Set `animation-timeline` after the `animation` shorthand, which resets it. Disable parallax and large movement under `prefers-reduced-motion`.

## Popover and anchor positioning

`popover` gives a menu or tooltip the top layer, light dismiss, and `Esc` handling without a library. It does not add menu roles or arrow-key movement.

```html
<button popovertarget="share">Share</button>
<div id="share" popover>…</div>
```
