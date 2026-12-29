# Browser extension (Manifest V3)

This example adds a context menu item that shortens a link and copies the result.

## manifest.json

```json
{
  "manifest_version": 3,
  "name": "PocketLink",
  "version": "1.0.0",
  "description": "Create short links from the right-click menu",
  "minimum_chrome_version": "157",
  "permissions": ["contextMenus", "storage", "notifications", "clipboardWrite"],
  "host_permissions": ["https://api-ssl.bitly.com/*"],
  "background": { "service_worker": "background.js", "type": "module" },
  "options_ui": { "page": "options.html", "open_in_tab": true },
  "icons": { "16": "icons/icon16.png", "48": "icons/icon48.png", "128": "icons/icon128.png" }
}
```

Ask for the fewest permissions. The Chrome Web Store reviews each one, and users see a warning for broad host access.

## Service worker

```javascript
// background.js
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: 'create-shortlink',
    title: 'Create short link',
    contexts: ['page', 'link']
  });
});

chrome.contextMenus.onClicked.addListener(async (info) => {
  if (info.menuItemId !== 'create-shortlink') return;
  try {
    const shortUrl = await createShortlink(info.linkUrl ?? info.pageUrl);
    await navigator.clipboard.writeText(shortUrl);
    notify('Short link copied', shortUrl);
  } catch (error) {
    notify("Couldn't create the link", error.message);
  }
});

async function createShortlink(longUrl) {
  const { apiToken } = await chrome.storage.local.get('apiToken');
  if (!apiToken) throw new Error('Add an API token in the extension options.');

  const response = await fetch('https://api-ssl.bitly.com/v4/shorten', {
    method: 'POST',
    headers: { Authorization: `Bearer ${apiToken}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ long_url: longUrl })
  });
  if (!response.ok) throw new Error(`Bitly returned HTTP ${response.status}.`);
  return (await response.json()).link;
}

function notify(title, message) {
  chrome.notifications.create({ type: 'basic', iconUrl: 'icons/icon48.png', title, message });
}
```

- Register listeners at the top level of the file. Chrome stops an idle service worker and starts it again for an event, so keep state in `chrome.storage`, not in variables.
- Chrome 157 and later let a service worker write to the clipboard with the `clipboardWrite` permission. To support an older version, use an [offscreen document](https://developer.chrome.com/docs/extensions/reference/api/offscreen).
- Firefox runs Manifest V3 background code as an event page (`background.scripts`), not a service worker. Test there separately.

## Options page

```html
<!-- options.html -->
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>PocketLink options</title>
  <link rel="stylesheet" href="options.css">
</head>
<body>
  <h1>PocketLink options</h1>
  <form id="settings">
    <label for="api-token">Bitly API token</label>
    <input type="password" id="api-token" autocomplete="off" required>
    <button>Save</button>
  </form>
  <p id="status" role="status"></p>
  <script type="module" src="options.js"></script>
</body>
</html>
```

```javascript
// options.js
const status = document.getElementById('status');

document.getElementById('settings').addEventListener('submit', async (event) => {
  event.preventDefault();
  const apiToken = document.getElementById('api-token').value.trim();
  try {
    const response = await fetch('https://api-ssl.bitly.com/v4/user', {
      headers: { Authorization: `Bearer ${apiToken}` }
    });
    if (!response.ok) throw new Error(`Bitly returned HTTP ${response.status}.`);
    await chrome.storage.local.set({ apiToken });
    status.textContent = 'Saved.';
  } catch (error) {
    status.textContent = `Not saved. ${error.message}`;
  }
});
```

- Extension pages block inline scripts and remote code. Put all code in packaged files.
- `chrome.storage.sync` copies data to every browser where the user is signed in. Keep a token in `chrome.storage.local`. That storage is not encrypted, so ask for a token with limited access.
