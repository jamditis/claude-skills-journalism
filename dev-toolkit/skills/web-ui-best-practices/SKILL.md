---
name: web-ui-best-practices
description: Design and review how a web interface behaves - perceived speed, loading and empty states, navigation, URLs, keyboard and touch use, button and error copy, and saved work. Use when building or critiquing a web app, dashboard, or internal tool.
---

# Web UI best practices

Principles for web interfaces that feel fast, intentional, and respectful of the user's time. Each rule is a smell test. Violating one is fine if you have a reason; violating several means the UI needs work.

These are design opinions unless a rule names a standard. For a WCAG audit, use `accessibility-compliance`. To check that a shared component change reached every page, use `surface-completeness`.

## Speed

Aim to show a response within 100ms, which people [perceive as instant](https://www.nngroup.com/articles/response-times-3-important-limits/). In field data, a good [Interaction to Next Paint](https://web.dev/articles/inp) is 200ms or less at the 75th percentile. If the work takes longer, respond first and finish later.

- Show the result before the server confirms it, when the action is likely to succeed and easy to undo. Do not do this for payments, publishing, or messages.
- Debounce the network request, never the visible response to typing.
- Prefetch likely next routes on hover or viewport entry.
- Animate `transform` and `opacity`, not `top`, `left`, `width`, or `height`. Add `will-change` only for a measured problem.

```js
// Optimistic delete: remove the item now and restore it if the server refuses
async function handleDelete(item) {
  const index = items.findIndex((i) => i.id === item.id);
  setItems((prev) => prev.filter((i) => i.id !== item.id));
  try {
    await api.delete(`/items/${item.id}`);
  } catch {
    setItems((prev) => prev.toSpliced(index, 0, item));
    toast("Couldn't delete. Restored.");
  }
}
```

### Loading states

When you know the shape of the content, render a skeleton that matches the layout, then swap in the real content. A spinner is right for a short action inside a button. Show progress for work that takes more than about 10 seconds.

```css
.skeleton {
  background: #e8e8e8;
  border-radius: 4px;
}

@media (prefers-reduced-motion: no-preference) {
  .skeleton {
    background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
  }
}

@keyframes shimmer {
  from { background-position: 200% 0; }
  to { background-position: -200% 0; }
}
```

Set `aria-busy="true"` on the region while it loads, and hide the skeleton shapes from screen readers.

## Use the platform first

Container queries, `:has()`, view transitions, scroll-driven animations, popovers, and anchor positioning now work in current Chrome, Safari, and Firefox. Reach for them before you add a library. [references/modern-css.md](references/modern-css.md) has the first version of each browser, samples, and fallbacks.

## No product tours

If you need a tour to explain your UI, the UI is wrong. Instead:

- Empty states that teach by doing ("Create your first project")
- Progressive disclosure: show features when they become relevant
- Inline hints that disappear after first use
- Defaults that work without configuration

## URLs

Slugs are short, readable, and human-guessable.

```
Good:  /projects/weather-app
       /settings/billing
       /stories?status=draft&sort=updated

Bad:   /projects/550e8400-e29b-41d4-a716-446655440000
       /app?view=settings&tab=billing&subsection=plan
       /dashboard#!/module/documents/list?filter=active
```

- Use the path for what the page is, and the query string for filters, sorting, and search.
- Derive slugs from user-provided names. Redirect the old slug after a rename.
- Aim for 3 segments or fewer.
- A readable URL is not access control. Check permission on every request, and use a long random ID for a link that works without sign-in.

## Persistent resumable state

Users leave and come back. Respect that.

- Save drafts to the server, or to `localStorage` when the content is not sensitive.
- Restore scroll position on back navigation.
- Put the current view in the URL, so that a shared link reproduces it.

```js
// Persist form state across sessions
function usePersistentForm(key, defaults) {
  const [state, setState] = useState(() => {
    try {
      return { ...defaults, ...JSON.parse(localStorage.getItem(key)) };
    } catch {
      return defaults;
    }
  });

  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(state));
    } catch {
      // Storage is full or blocked; the form still works
    }
  }, [key, state]);

  return [state, setState];
}
```

`localStorage` is readable by every script on the origin and by the next person at a shared computer. Do not store passwords, source names, or unpublished confidential copy there. Clear the draft after a successful submit.

## Color restraint

No more than 3 interface colors: one primary, one accent, one for danger. Everything else is a shade of gray.

```css
:root {
  --color-primary: #2563eb;   /* White text: 5.2:1 */
  --color-accent: #f59e0b;    /* Dark text only */
  --color-danger: #dc2626;    /* White text: 4.8:1 */

  --gray-50: #fafafa;
  --gray-100: #f4f4f5;
  --gray-200: #e4e4e7;
  --gray-400: #a1a1aa;        /* Too light for text on white */
  --gray-600: #52525b;
  --gray-900: #18181b;
}
```

- Create hierarchy with size, weight, and lightness before you add a hue.
- Never use color alone to show a state. Add text or an icon.
- Check contrast again in dark mode. Inverted grays usually need a lighter primary color.
- Chart series are data, not interface. They need their own palette.

## Quiet scrollbars

Make scrollbars thin and calm, but do not remove them. A hidden scrollbar takes away the sign that there is more content, and takes the drag control from people who use a mouse.

```css
.scroll-container {
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: var(--gray-400) transparent;
}
```

Make a scroll region that has no focusable content reachable with the keyboard: add `tabindex="0"`, a `role`, and a label.

## Shallow navigation

Keep common destinations within about 3 steps. This is a prompt to look for buried pages, not a law: [research does not support a 3-click limit](https://www.nngroup.com/articles/3-click-rule/). Clear labels matter more than the count.

- Keep the main navigation visible on desktop, not behind a hamburger.
- Use breadcrumbs to show depth, not to replace navigation.

### Command palette

An app with many pages or frequent repeat users needs `Cmd+K` / `Ctrl+K`. It is a shortcut, so everything in it must also be reachable without it.

```js
useEffect(() => {
  function handleKeyDown(e) {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      setCommandPaletteOpen(true);
    }
  }
  document.addEventListener("keydown", handleKeyDown);
  return () => document.removeEventListener("keydown", handleKeyDown);
}, []);
```

- Fuzzy search over page names, recent actions, and settings
- Keyboard shortcuts shown inline
- Most recent items first
- No categories until you have 20+ commands
- Focus moves into the palette when it opens and returns when it closes

## Clipboard

- One-click copy on codes, URLs, and IDs
- Paste from the clipboard into file uploads and image fields
- Never block paste in a password or verification code field

```js
async function copyToClipboard(text) {
  try {
    await navigator.clipboard.writeText(text);
    toast("Copied");
  } catch {
    toast("Couldn't copy. Select the text instead.");
  }
}
```

The Clipboard API needs HTTPS (or `localhost`) and a user action. Put the toast in a `role="status"` element, so that a screen reader announces it.

## Hit targets

WCAG 2.2 success criterion 2.5.8 (AA) sets a minimum of **24×24 CSS pixels**, with exceptions such as inline links and targets with enough space around them. Use **44px** for primary actions and touch screens.

```css
button, .btn, [role="button"] {
  min-height: 44px;
  min-width: 44px;
  padding: 10px 20px;
}

input:not([type="checkbox"], [type="radio"]), select, textarea {
  min-height: 44px;
  padding: 10px 12px;
  font-size: 16px;  /* Prevents iOS Safari zoom on focus */
}
```

- Leave at least 8px between adjacent targets.
- Don't rely on hover for anything essential. Touch and keyboard users don't have it.
- Keep a clear `:focus-visible` style on every control.

## Honest cancellation

One-click cancel. No guilt trips, no dark patterns, no "Are you sure you want to miss out?"

- The cancel button is always visible next to confirm.
- Unsubscribe is one click, not a preference center.
- Downgrading and account deletion don't require contacting support.

## Tooltips

Tooltips are a confession that the UI doesn't speak for itself.

- Use them to name icon-only buttons. The button still needs an accessible name of its own.
- Never put essential information in one, or repeat text that is already readable.
- Show them on keyboard focus as well as on hover, after about 300ms.
- Let the user dismiss one with `Esc` and move the pointer onto it without it closing ([WCAG 1.4.13](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html)).

## Copy

Active voice. Aim for 7 words or fewer in a label or message. Talk like a person, not a legal document.

```
Good:  "Project created"
       "Saved 2 minutes ago"
       "Delete 'Spring budget'? You can't undo this."

Bad:   "Your project has been successfully created!"
       "Changes were last saved approximately 2 minutes ago"
       "Are you sure you want to proceed?"
```

- Buttons say what happens: "Save", "Delete project", "Send", not "Submit", "OK", or "Yes"
- Error messages say what happened and what to do next
- Never blame the user ("Invalid input" → "Enter a valid email")
- Sentence case everywhere

## Optical alignment

The eye doesn't see pixels, it sees weight. Align by eye after you align by number.

- Shift a play icon 2-3px right inside its circle to make it look centered.
- Give an icon next to text a 1-2px vertical offset if the glyph needs it.
- Make bottom padding 1-2px larger than top padding when text looks low.

```css
.play-button svg {
  transform: translateX(2px);
}
```

## Reading flow

Put the most important content at the start of the page and the start of each line. People [scan in an F shape](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) when nothing else guides them, and then they miss what is outside it. Headings, short paragraphs, and lists break that pattern.

- Labels go above inputs, not beside them.
- The column that people scan most is first in a table. Numbers align right.
- Body text aligns to the start. Center only short headings.
- Use logical properties (`margin-inline-start`, `text-align: start`), so that the layout also works in right-to-left languages.

## Reassurance about loss

Users fear losing work. Prevent it and prove it.

- Auto-save with a visible "Saved" time, and an equally visible failure
- Undo after destructive actions (soft delete, not hard delete)
- Version history for anything longer than a social post
- Confirmation only for irreversible actions, not routine ones

```js
// Warn on unsaved changes. Add the listener only while there is something to lose.
useEffect(() => {
  if (!hasUnsavedChanges) return;
  const warn = (e) => e.preventDefault();
  window.addEventListener("beforeunload", warn);
  return () => window.removeEventListener("beforeunload", warn);
}, [hasUnsavedChanges]);
```

Mobile browsers often skip `beforeunload`. Save the draft on `visibilitychange` as well.

## Copyable brand assets

For a public product or publication, ship a `/brand` or `/press` page. Don't make people screenshot your logo.

- SVG logo with a transparent background
- Color codes, font names, and weights
- Usage guidelines (minimum size, clear space, don'ts)
- One ZIP download

## Checklist

- [ ] Interactions respond within 100ms, or show that work has started
- [ ] Skeletons where the layout is known; loading, empty, and error states all exist
- [ ] No product tour
- [ ] URLs are readable and reproduce the view
- [ ] State survives a reload
- [ ] 3 interface colors plus grays, with checked contrast
- [ ] Scrollbars are quiet but present
- [ ] Common destinations are within about 3 steps
- [ ] `Cmd+K` works in an app with many pages
- [ ] Copy buttons on codes, URLs, and IDs
- [ ] 44px primary targets, 24px minimum
- [ ] Every action works with a keyboard and shows focus
- [ ] Cancel is honest and one click
- [ ] Tooltips only name icon-only buttons
- [ ] Labels and messages are active and short
- [ ] Alignment looks right, not only measures right
- [ ] The important content comes first
- [ ] Auto-save shows its status, and destructive actions can be undone
- [ ] Motion respects `prefers-reduced-motion`
- [ ] A public product has a brand kit
