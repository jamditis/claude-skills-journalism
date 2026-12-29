# Keyboard access and forms

## Skip link

A link and a focusable target are enough. No script is needed.

```html
<a class="skip-link" href="#main">Skip to main content</a>
<header>…</header>
<main id="main" tabindex="-1">…</main>
```

```css
.skip-link:not(:focus) {
  position: absolute;
  transform: translateY(-200%);
}
```

## Dialogs

Use `<dialog>` and `showModal()`. The browser makes the rest of the page inert, closes the dialog with `Esc`, and returns focus to the control that opened it.

```html
<button type="button" id="open-share">Share</button>

<dialog id="share" aria-labelledby="share-title">
  <h2 id="share-title">Share this story</h2>
  <form method="dialog"><button>Close</button></form>
</dialog>

<script type="module">
  const dialog = document.querySelector('#share');
  document.querySelector('#open-share').addEventListener('click', () => dialog.showModal());
</script>
```

A hand-written focus trap has to do all of this itself. Keep one only if you maintain a component that already has it.

## Focus styles

```css
:focus-visible {
  outline: 2px solid #005fcc;
  outline-offset: 2px;
}
```

Never write `outline: none` without a replacement. If a sticky header covers focused elements, set `scroll-padding-top` on `html` to the height of the header.

## Motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

```javascript
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
if (!reducedMotion.matches) startScrollStory();
```

A loading indicator can stay. Parallax, animated heroes, and auto-playing video must stop. Anything that moves by itself for more than five seconds also needs a pause control for every reader (WCAG 2.2.2).

## Forms

```html
<div class="form-group">
  <label for="email">Email address (required)</label>
  <p id="email-hint">We'll use this to send you the newsletter.</p>
  <input type="email" id="email" name="email" required
         autocomplete="email" aria-describedby="email-hint email-error">
  <p id="email-error" class="error" role="alert"></p>
</div>
```

```javascript
function setError(input, message) {
  const error = document.getElementById(`${input.id}-error`);
  input.setAttribute('aria-invalid', String(Boolean(message)));
  error.textContent = message;   // An empty string clears the error
}
```

- Keep the empty `role="alert"` element in the page. A screen reader announces text that is added to it, but can miss an alert that appears already filled.
- Say how to fix the problem: "Enter an address like name@example.org", not "Invalid input".
- When a form has several errors, move focus to the first field with an error, or to a summary that links to each one.
- Validate on submit or when the reader leaves the field, not on each key press.
- Set `autocomplete` on personal data fields (WCAG 1.3.5).
