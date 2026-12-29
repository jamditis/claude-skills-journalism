# Terminals, recording, and calls

## Terminal (node-pty)

`node-pty` is a native module. Run it in the main process or a utility process, never in the renderer.

```javascript
const os = require('node:os');
const { ipcMain } = require('electron');
const pty = require('node-pty');

const terminals = new Map();

function openTerminal(tabId, webContents) {
  const isWindows = process.platform === 'win32';
  const shell = isWindows ? 'powershell.exe' : process.env.SHELL || '/bin/bash';
  const terminal = pty.spawn(shell, isWindows ? ['-NoLogo'] : [], {
    name: 'xterm-256color',
    cols: 80,
    rows: 24,
    cwd: os.homedir(),
    env: process.env
  });

  terminals.set(tabId, terminal);
  terminal.onData((data) => {
    if (!webContents.isDestroyed()) webContents.send('terminal:data', { tabId, data });
  });
  terminal.onExit(() => terminals.delete(tabId));
}

ipcMain.on('terminal:write', (event, { tabId, data }) => {
  if (isAppFrame(event.senderFrame)) terminals.get(tabId)?.write(data);
});

ipcMain.on('terminal:resize', (event, { tabId, cols, rows }) => {
  if (isAppFrame(event.senderFrame)) terminals.get(tabId)?.resize(cols, rows);
});
```

`isAppFrame` is the sender check from the skill's IPC section. It matters most here: a page that can write to this channel can run any command as the user. Never load remote content in the same window.

Kill each terminal when its tab or window closes. Rebuild the module after an Electron upgrade if the app reports a `NODE_MODULE_VERSION` mismatch (`npx electron-builder install-app-deps`).

## Microphone recording

```typescript
const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
const chunks: Blob[] = [];

recorder.ondataavailable = (event) => chunks.push(event.data);
recorder.onstop = () => {
  stream.getTracks().forEach((track) => track.stop());   // Turns off the microphone
  saveRecording(new Blob(chunks, { type: recorder.mimeType }));
};

recorder.start();
// Later: recorder.stop();
```

- Allow the `media` permission in `session.setPermissionRequestHandler()`, for the app's own origin only.
- On macOS, add `NSMicrophoneUsageDescription` to `mac.extendInfo` and the `com.apple.security.device.audio-input` entitlement. Ask with `systemPreferences.askForMediaAccess('microphone')`.

## Screen capture

`getDisplayMedia()` fails in Electron until the main process handles the request:

```javascript
const { desktopCapturer, session } = require('electron');

session.defaultSession.setDisplayMediaRequestHandler(async (_request, callback) => {
  let chosen = null;
  try {
    const sources = await desktopCapturer.getSources({ types: ['screen', 'window'] });
    chosen = await askUserToChoose(sources);
  } catch (error) {
    console.error('No capture source', error);   // Also when the user cancels the Linux picker
  }
  callback(chosen ? { video: chosen } : null);   // null refuses the request
});
```

Always let the user choose the source. macOS also requires the Screen Recording permission, and macOS 14.2 and later need `NSAudioCaptureUsageDescription` to capture system audio.

## Calls (PeerJS)

```typescript
import Peer from 'peerjs';

const peer = new Peer(peerId, { host: 'peer.example.org', port: 443, secure: true });

peer.on('call', async (call) => {
  if (!(await userAccepts(call.peer))) return call.close();
  call.answer(localStream);
  call.on('stream', playRemoteStream);
});

const call = peer.call(remotePeerId, localStream);
call.on('stream', playRemoteStream);

// Switch the camera to a shared screen without a new call
const screen = await navigator.mediaDevices.getDisplayMedia({ video: true });
const sender = call.peerConnection.getSenders().find((s) => s.track?.kind === 'video');
await sender?.replaceTrack(screen.getVideoTracks()[0]);
```

A peer ID is not proof of identity. Do not answer automatically, and use IDs that cannot be guessed. Calls between restrictive networks also need a TURN server.

`peer.on` runs outside React's render cycle, so a handler that reads state sees the value from the render that created it. Keep the current value in a ref, or register the handler again when the value changes.
