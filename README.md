# PixelMug Studio

PixelMug Studio is a local development, run, and debugging environment for Bubble applications that work with PixelMug devices. An application contains a Bot and can optionally include a WebApp and on-device MicroPython code.

## Requirements

- Node.js 24 or later
- A Bubble account and Bot token
- A PixelMug connected to the same local network as the computer and Bubble App

## Quick start

```sh
npm ci
npm run build
npm start
```

Open the Studio URL printed in the terminal. The management service listens only on the local computer. The WebApp gateway is available on the local network at `pixelmug-studio.local:7979`, so the computer, Bubble App, and PixelMug must be able to reach one another.

## Typical application layout

```text
example-app/
├─ bot/                  # Required
│  └─ index.js           # Select this as the Bot entry in Studio
├─ webapp/               # Optional; contains index.html
└─ mpy/                  # Optional on-device MicroPython application
   ├─ __main__.py        # Required 
   └─ mps.json           # Required
```

Studio supports Bot-only applications as well as applications that combine a Bot with a WebApp, MicroPython code, or both.

## Workflow

1. Sign in with your Bubble account.
2. Select a local application and configure its Bot entry.
3. Set the Bot token in **My Bubble**.
4. Start the application. Using the account signed in to Studio, send `/test-in-this-chat` in the Bubble private or group chat you want to test. The **Run & debug** page provides a copy button.
5. Studio prepares only that chat's bound devices for WebREPL. Enable automatic MPY deployment, or open the WebApp to load the application.
6. Inspect Bot, WebApp, deployment, and device logs in **Run & debug**.

In a group application, each player binds their own device to the Bot in the Bubble App. Studio can load MPY onto any online device bound to the running Bot, including a device owned by another player, when Studio and the device can reach each other over the local network. The device picker in **My Bubble** still lists only devices owned by the Studio login.

Each new debug run waits for `/test-in-this-chat`. Until then, the device cards preview the last test chat and device shortcuts remain hidden. Send the command in another chat to switch: Studio cancels the previous deployment, requests a normal reboot of the old devices, then prepares the new chat's devices. Failed reboot acknowledgements appear in Studio. Ordinary messages, bindings in other chats, and WebApp opens do not select a test chat. The command is intercepted only in Studio and is never registered in the Bot's published command menu.

Replacing a device in the selected chat also stops its previous debug session. If its old binding is no longer valid, Studio can reboot it through the original authenticated WebREPL connection. Unconfirmed cleanup remains visible in Studio and is recorded in `debug/<runId>/device-cleanup.json`. When another chat reuses that device, Studio waits for normal mode and network recovery before preparing REPL again.

WebREPL cleanup first verifies a separate probe command's `OK`, random marker, and return to the raw REPL prompt. It then sends the reset command without waiting for another `OK` or a disconnect notification, since rebooting can discard both. This records a reboot request sent, rather than a completed reboot.

Runtime logs are written to `debug/<runId>/` in the selected application directory. These generated directories are ignored by Git.

MPY applications can call `mpyvm_event.report()` during Studio debugging and
when installed as an MPS. Studio relays application events over the existing
LAN WebREPL connection. `INFO` reaches the Bot and WebApp as `mpyVmEvent`, and
`ERROR` as `mpyVmError`. A successful report means the local transport
accepted the event. Studio emits the install and launch status events
separately from application reports.

## Cloud deployment (MVP)

Start the local deployment control service separately from Studio. Studio listens on `8787`; the deployment service should listen on `8788`:

```powershell
cd ..\auto-deploy
$env:PORT = "8788"
node src/server.mjs
```

Then start Studio in another terminal:

```powershell
cd ..\studio
npm start
```

Open **Deploy application**, click **Apply server**, select an idle server, click **Load current project**, enter the MPS ID, then use **Create deployment** and **Upload release**. The current project is packaged by Studio; `mpy/` is excluded from the Docker archive because MPY is uploaded separately.
## Documentation

Read the developer documentation at [PixelMug Docs](https://bubble-pixelmug.github.io/pixelmug-docs/en/).
See the [changelog](CHANGELOG.md) for what changed in each Studio release.

## Development

```sh
npm run dev       # Start the Vite development server
npm run build     # Build the Studio UI into ui-dist/
npm start         # Start the Studio server
```

### Project layout

```text
src/               Node.js server, runtime adapters, deployment, and gateway code
ui/                Vue user interface source
ui-dist/           Generated UI build output
test/              Automated tests
```

Runnable projects and development resources live in the separate `dev-resources` repository. In the monorepo workspace it is expected at `../../dev-resources` relative to this package. The Studio installer does not bundle those resources; clone that repository separately when running the resource-backed example commands or tests.


## Windows package

Build an unsigned Windows x64 NSIS installer with:

```sh
npm run package:win
```

The installer is written to `release/`. To test the unpacked application without creating an installer, run `npm run package:win:dir`.

## macOS packages

Build unsigned DMG installers for Apple silicon and Intel Macs with:

```sh
npm run package:mac
```

To build just one architecture, run `npm run package:mac:arm64` (Apple silicon) or `npm run package:mac:x64` (Intel). The DMG files are written separately to `release/mac/arm64/` and `release/mac/x64/`.

## GitHub release workflow

The repository includes a GitHub Actions workflow at `.github/workflows/release.yml`. Push a version tag such as `v0.1.1` to build and publish installers automatically:

```sh
git tag v0.1.1
git push origin v0.1.1
```

The workflow builds a Windows x64 NSIS installer, a macOS Intel DMG, and a macOS Apple silicon DMG on native GitHub-hosted runners. After all builds succeed, the installers are attached to a GitHub Release for the tag. The packages are currently unsigned; production distribution should add Windows code signing and Apple Developer signing and notarization credentials.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and pull request guidelines.

## Security

See [SECURITY.md](SECURITY.md) for vulnerability reporting guidance.

## License

This project is licensed under the [MIT License](LICENSE).

## Cloud deployment configuration

Studio uses the official auto-deploy control service at
`https://auto-deploy.lh-01.deploy.jeejio.com`.

Studio forwards the logged-in Creator session token to auto-deploy. Auto-deploy
validates that token through Creator's introspection endpoint, so no shared
deployment access token is needed. The deploy page supports BYOC only: it creates
a one-time registration command for a VPS purchased and managed by the user.
After the agent registers over HTTPS, the VPS can run one project at a time;
stopping a deployment leaves the agent installed so another project can be
deployed later.
