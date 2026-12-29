---
name: electron-dev
description: Build, secure, and package Electron desktop apps, including those with React, TypeScript, and Vite. Use for IPC, preload scripts, windows, trays, node-pty, electron-builder, signing, and notarization.
---

# Electron desktop development

Patterns for Electron apps with a React and TypeScript renderer. Checked against Electron 45 and electron-builder 26 in December 2026.

Electron supports its latest three major versions. Read the project's installed version first, then check the [release timeline](https://www.electronjs.org/docs/latest/tutorial/electron-timelines) and the [breaking changes](https://www.electronjs.org/docs/latest/breaking-changes) for every major version you cross in an upgrade.

## Security baseline

`contextIsolation` has been on by default since Electron 12, and renderers have been sandboxed by default since Electron 20. Set both anyway, so that a later edit has to turn them off in plain view:

```javascript
const path = require('node:path');
const { app, BrowserWindow } = require('electron');

function createWindow() {
  const win = new BrowserWindow({
    webPreferences: {
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
      webSecurity: true,
      preload: path.join(__dirname, 'preload.cjs')
    }
  });

  win.webContents.on('will-navigate', (event) => event.preventDefault());
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  return win;
}
```

`nodeIntegration: true` turns the sandbox off for that window. Then work through the rest of Electron's [security checklist](https://www.electronjs.org/docs/latest/tutorial/security). These items are missed most often:

- **IPC:** check the sender and every argument in the main process. Any frame in the window can send a message.
- **Preload:** expose one narrow method for each operation. Never expose `ipcRenderer`, and never pass its `event` object to a callback.
- **Permissions:** Electron approves permission requests unless you set `session.setPermissionRequestHandler()`. Allow only the permissions and origins that the app needs.
- **Content Security Policy:** set one for every page that the app loads.
- **Local pages:** serve them from a custom protocol (`protocol.handle`) instead of `file://`, which has broader privileges.
- **`shell.openExternal`:** parse the URL and allow only `https:`, or a short list of schemes. An untrusted `file:` URL can run a program.

### Fuses and ASAR integrity

Fuses are switches that are set in the Electron binary at package time. Two of them protect the app code, and both are off by default:

- `EnableEmbeddedAsarIntegrityValidation` checks `app.asar` against a hash in the binary. It works on macOS and Windows, but not on Linux.
- `OnlyLoadAppFromAsar` stops Electron from loading app code from outside `app.asar`. Without it, an attacker can bypass the integrity check.

Also turn off `RunAsNode` unless the app uses `child_process.fork`, and turn off the `NODE_OPTIONS` and `--inspect` fuses. See [references/packaging.md](references/packaging.md) for the electron-builder settings. In an app without electron-builder, use `@electron/fuses`.

## Project structure

```
app/
├── electron/
│   ├── main.cjs              # Main process
│   └── preload.cjs           # Context bridge for IPC
├── src/
│   ├── components/
│   ├── services/             # API clients and business logic
│   ├── types.ts              # Shared IPC types
│   ├── App.tsx
│   └── index.tsx
├── build/                    # Entitlements and icons
├── package.json
├── vite.config.ts
└── electron-builder.yml
```

The main process can use CommonJS, or ES modules since Electron 28 (`main.mjs`, or `"type": "module"`). A sandboxed preload script cannot use ES module imports, so keep the preload in CommonJS or bundle it.

## IPC

**Main process:**

```javascript
const { ipcMain } = require('electron');

function isAppFrame(frame) {
  return frame !== null && frame.origin === APP_ORIGIN;
}

ipcMain.handle('notes:save', async (event, note) => {
  if (!isAppFrame(event.senderFrame)) throw new Error('Unexpected sender');
  if (typeof note !== 'string' || note.length > 100_000) throw new Error('Invalid note');
  return saveNote(note);
});
```

Set `APP_ORIGIN` to the origin that you serve: the Vite address in development, and your custom protocol (for example, `app://bundle`) in the packaged app. Register that protocol with `standard: true` before the `ready` event, or its URLs have the origin `null`.

An error thrown in a handler rejects the promise in the renderer. The renderer receives only the message, so send a typed result object if it must tell one failure from another.

**Preload:**

```javascript
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('notes', {
  save: (note) => ipcRenderer.invoke('notes:save', note),
  onChanged: (callback) => {
    const handler = (_event, note) => callback(note);
    ipcRenderer.on('notes:changed', handler);
    return () => ipcRenderer.removeListener('notes:changed', handler);
  }
});
```

**Renderer (React):**

```typescript
await window.notes.save(draft);

useEffect(() => window.notes.onChanged(setNote), []);
```

Returning the unsubscribe function is what stops a duplicate listener after each remount.

## System tray

Hide the window on close, but let a real quit through. Set the flag in `before-quit`, which runs for the tray menu, the app menu, and the keyboard shortcut:

```javascript
const path = require('node:path');
const { app, Menu, nativeImage, Tray } = require('electron');

let tray;              // Module scope: a collected Tray object loses its icon
let isQuitting = false;

app.on('before-quit', () => { isQuitting = true; });

function createTray(mainWindow) {
  const icon = nativeImage.createFromPath(path.join(__dirname, '../assets/tray-icon.png'));
  tray = new Tray(icon.resize({ width: 16, height: 16 }));
  tray.setToolTip('App name');
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: 'Show', click: () => mainWindow.show() },
    { label: 'Quit', click: () => app.quit() }
  ]));

  mainWindow.on('close', (event) => {
    if (isQuitting) return;
    event.preventDefault();
    mainWindow.hide();
  });
}
```

Linux desktops differ in tray support. Keep another way to show and quit the app.

## Global shortcuts

```javascript
const { app, globalShortcut } = require('electron');

app.whenReady().then(() => {
  const registered = globalShortcut.register('CommandOrControl+Shift+Y', toggleRecording);
  if (!registered) reportShortcutConflict();
});

app.on('will-quit', () => globalShortcut.unregisterAll());
```

`register` returns `false` when another app holds the shortcut. Tell the user and let them choose another one.

## Embedded web content

Use `WebContentsView`. `BrowserView` has been deprecated since Electron 30, and Electron plans to remove it in version 47.

```javascript
const { WebContentsView } = require('electron');

const view = new WebContentsView();
mainWindow.contentView.addChildView(view);
view.setBounds({ x: 0, y: 80, width: 800, height: 520 });
view.webContents.loadURL('https://example.com');

mainWindow.on('closed', () => view.webContents?.close());
```

Four differences matter in a migration:

- Closing the window does not destroy the view's `webContents`. Close it yourself, or it leaks.
- There is no `setAutoResize`. Call `setBounds` from the window's `resize` event.
- The default background is opaque white. Call `view.setBackgroundColor('#00000000')` for a transparent view.
- `addChildView` on a view that is already attached moves it to the front.

See the [migration guide](https://www.electronjs.org/blog/migrate-to-webcontentsview).

## References

- [references/packaging.md](references/packaging.md): electron-builder configuration, fuses, macOS notarization, and Windows signing.
- [references/terminal-and-media.md](references/terminal-and-media.md): node-pty terminals, microphone recording, screen capture, and PeerJS calls.

## Upgrade notes

| Version | Change |
|---|---|
| 42 | The npm package no longer downloads the binary in `postinstall`. The first run downloads it, or CI can run `npx install-electron --no`. |
| 44 | `clipboard` is no longer available in the renderer; call it from the main process or the preload bridge. macOS 12, 32-bit Windows, and 32-bit ARM Linux are no longer supported. |
| 45 | Sandboxed preload scripts no longer have the `events`, `timers`, and `url` modules or the `Buffer` and `setImmediate` globals. |
| 47 (planned) | `BrowserView` is removed. |
