# Alpine.js 3, CSP build

Alpine adds small interactions to a mostly static page. Use its [CSP build](https://alpinejs.dev/advanced/csp), which works without `'unsafe-eval'`. The CSP build accepts simple expressions in attributes, but not arrow functions, property assignments such as `user.name = 'x'`, or globals. Put that logic in a component file on the same origin.

```html
<script defer src="/js/alpine-components.js"></script>
<script defer src="/vendor/alpine-csp-3.17.6.min.js"></script>

<!-- Toggle visibility -->
<div x-data="togglePanel">
  <button @click="toggle" :aria-expanded="open">Toggle</button>
  <div x-show="open" x-transition>Content here</div>
</div>

<!-- Two-way binding + computed -->
<div x-data="nameForm">
  <label>First name <input x-model="first"></label>
  <label>Last name <input x-model="last"></label>
  <p x-text="fullName"></p>
</div>

<!-- Fetch on mount -->
<div x-data="itemList">
  <p x-show="failed" role="alert">Couldn't load the list. Reload the page.</p>
  <ul>
    <template x-for="item in items" :key="item.id">
      <li x-text="item.title"></li>
    </template>
  </ul>
</div>
```

```javascript
// public/js/alpine-components.js, loaded before the deferred CSP runtime
document.addEventListener('alpine:init', () => {
  Alpine.data('togglePanel', () => ({
    open: false,
    toggle() { this.open = !this.open; }
  }));

  Alpine.data('nameForm', () => ({
    first: '',
    last: '',
    get fullName() { return `Hello, ${this.first} ${this.last}`; }
  }));

  Alpine.data('itemList', () => ({
    items: [],
    failed: false,
    async init() {          // Alpine calls init() automatically
      try {
        const response = await fetch('/api/items');
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        this.items = await response.json();
      } catch {
        this.failed = true;
      }
    }
  }));
});
```

htmx and Alpine work on the same page: htmx swaps in a server-rendered fragment, and Alpine handles the local state of that fragment, such as open or closed.
