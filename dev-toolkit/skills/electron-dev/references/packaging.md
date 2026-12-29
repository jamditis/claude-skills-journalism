# Packaging, signing, and notarization

Settings for electron-builder 26. Check a changed file against the [configuration reference](https://www.electron.build/configuration).

## electron-builder.yml

```yaml
appId: com.example.appname
productName: AppName
directories:
  output: release

electronFuses:
  runAsNode: false
  enableNodeOptionsEnvironmentVariable: false
  enableNodeCliInspectArguments: false
  enableEmbeddedAsarIntegrityValidation: true
  onlyLoadAppFromAsar: true

win:
  target:
    - target: nsis
      arch: [x64]
  icon: build/icon.ico

nsis:
  oneClick: false
  allowToChangeInstallationDirectory: true

mac:
  target:
    - target: dmg
      arch: [x64, arm64]
    - target: zip
      arch: [x64, arm64]
  icon: build/icon.icns
  entitlements: build/entitlements.mac.plist
  entitlementsInherit: build/entitlements.mac.plist
  notarize: true

linux:
  target:
    - target: AppImage
      arch: [x64]
  icon: build/icon.png

publish:
  provider: github
  owner: username
  repo: repo-name
```

- The `zip` target is required for macOS auto-update with `electron-updater`. The `dmg` target alone is not enough.
- electron-builder unpacks native `.node` files from the ASAR archive automatically. Do not copy them with `extraResources`: the package looks for them in its own directory.
- Run the packaged app after you change a fuse. `runAsNode: false` breaks `child_process.fork` in the main process; use `utilityProcess.fork` instead.

## macOS

Gatekeeper blocks a downloaded app that is not signed with a Developer ID certificate and notarized.

`mac.notarize` is a boolean. When it is not set, electron-builder notarizes only if it finds credentials. electron-builder 26 only warns when the credentials are missing, even with `true`, and still writes the app. Version 27 makes them mandatory. An older configuration with `notarize: { teamId: ... }` is no longer valid.

Supply one set of credentials through the environment:

- `APPLE_API_KEY`, `APPLE_API_KEY_ID`, and `APPLE_API_ISSUER`. electron-builder recommends this App Store Connect API key.
- `APPLE_ID`, `APPLE_APP_SPECIFIC_PASSWORD`, and `APPLE_TEAM_ID`.
- `APPLE_KEYCHAIN` and `APPLE_KEYCHAIN_PROFILE`.

Check the result before you upload it. This command fails when the app has no notarization ticket:

```bash
xcrun stapler validate "dist/mac-arm64/My App.app"
```

## Windows

Sign the installer and the app, but do not promise that signing removes the SmartScreen warning. Reputation builds from downloads over time. An extended validation (EV) certificate no longer gives immediate reputation, so do not buy one for that reason. Microsoft recommends [Azure Artifact Signing](https://learn.microsoft.com/windows/apps/package-and-deploy/code-signing-options) (formerly Trusted Signing) for most apps outside the Microsoft Store.

- For Azure Artifact Signing, set `win.azureSignOptions` with `endpoint`, `codeSigningAccountName`, `certificateProfileName`, and `publisherName`.
- For a certificate file, set `CSC_LINK` and `CSC_KEY_PASSWORD` in the environment. Certificate authorities now issue code-signing keys on hardware tokens or in cloud key storage, so an exportable file is usually an older certificate.

Keep every signing credential in the CI secret store, not in the configuration file.

## Test the package

A development run does not exercise the ASAR archive, the fuses, or the custom protocol.

```bash
npx electron-builder --dir        # Unpacked app, without an installer
npx electron-builder              # Installers for the current platform
npx @electron/fuses read --app release/linux-unpacked/appname
```

Build macOS packages on macOS. Build Windows packages on Windows when the app has native modules.
