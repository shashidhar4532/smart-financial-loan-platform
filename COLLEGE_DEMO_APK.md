# College demo on the same Wi-Fi

The Android app connects to Express on the laptop. Express calls Python over
loopback; loan data and experimental model artifacts remain on the laptop. The
APK does not contain a Python server or make the bank data/model work offline.
Expo cloud builds package the mobile app only; the backend is not deployed there.

## Daily demo startup

From the project folder:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-Demo.ps1
```

This detects the active laptop IPv4 address, starts Python/Express if needed,
checks API health, prints the address, and updates the default for future demo
builds. It reuses already-running listeners. Use `-LaptopIP 192.168.1.20` if the
laptop has multiple networks/VPNs and automatic selection chooses the wrong one.
Use `-Expo` while testing in Expo Go. A finished standalone demo APK does not
require Metro/Expo to stay running, but does require Python and Express.

Connect the phone to the same Wi-Fi. In the app, open **Settings > Demo server**,
enter the printed API address and tap **Test and save connection**. For example:
`http://10.121.209.223:3000/api`. The app saves only this address locally, not a
financial profile. A changed Wi-Fi/IP can be fixed in Settings without rebuilding
the APK. Failed connection tests do not replace the saved working address.

The laptop must remain awake and reachable. Guest Wi-Fi/client isolation or a
firewall can prevent a phone from reaching it even on the same network. Verify
the printed `/health` URL in the phone's browser if connection testing fails.

## Free Expo cloud build

The dedicated `college-demo` profile in `mobile/eas.json` generates an installable
APK. `APP_VARIANT=college-demo` enables Android local HTTP through the SDK-compatible
expo-build-properties plugin; introspection verified `usesCleartextTraffic=true`.
Other native profiles do not enable this exception. Production configuration
requires an HTTPS API. Existing speech-recognition native configuration is retained.

Expo's Free plan currently includes 15 Android cloud builds per month in the
lower-priority queue: https://expo.dev/pricing . The user selected the Free plan;
do not enable paid upgrades. A free Expo account, project link and Android signing
credentials must be ready before submitting a build. Account authentication stays
in Expo's browser/CLI flow; never put passwords or account tokens in app files/chat.

Once first-time Expo sign-in and project linking are complete:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Build-DemoApk.ps1
```

The equivalent build command inside `mobile/` is:

```powershell
npx.cmd eas-cli build --platform android --profile college-demo
```

The Expo build page supplies the APK download/install link after the build succeeds.
Download on the Android phone, permit installation from that download source if
prompted, install, then test Settings/server connectivity and the app features.
No Play Store submission is required for this direct-install college demo.

`.easignore` excludes node_modules, generated exports, local native folders, logs,
test files and `.env` files. The explicit build profile includes only the public
laptop API address; backend secrets and training datasets are outside mobile/.
The source SDK is Expo55, which must not be changed merely to match a phone's
Expo Go version. A standalone APK contains its own native runtime.

## Current verification

25 mobile tests passed, including persistent API address restore/change/reset,
invalid-address rejection, non-mutating health tests and build-profile isolation.
TypeScript, Android JS export, Expo dependency compatibility and Android manifest
introspection passed. Start-Demo.ps1 reused the live services and verified all68
products. Expo account sign-in and project linking are complete. The first build was submitted
and is queued; no successful APK build or installed-device test is claimed yet.

Project: https://expo.dev/accounts/clgid2k27/projects/smart-financial-loans

Build: https://expo.dev/accounts/clgid2k27/projects/smart-financial-loans/builds/a6edc575-bcbb-4d3c-9f05-3670de5ad4a1

Expo project ID: 4adeec47-cf0e-4312-b164-d550d271b606. The mobile-only upload
was134KB; Android signing credentials were generated in the Expo account.
