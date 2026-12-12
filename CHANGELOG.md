# Changelog

## 0.1.4

- Added group device debugging. Studio can run MPY on online PixelMug devices bound to the Bot in the selected private or group chat, including devices owned by other participants.
- Added explicit chat selection with `/test-in-this-chat` for each new debug run. Switching chats or replacing a device binding cleans up superseded debug sessions and reports unconfirmed device reboots.
- Added project-level runtime environment variables for local debugging and cloud deployment.
- Added support for separate WebApp and Bot HTTP URLs through `STUDIO_BOT_PUBLIC_BASE_URL`.
- Added native MPY event relaying over LAN WebREPL. Reports from `mpyvm_event.report()` reach the Bot and WebApp as `mpyVmEvent` or `mpyVmError`.
- Added Bot HTTP route forwarding to the cloud runtime and support for excluding project paths from deployment archives.

## 0.1.3

- Added a cloud deployment workspace for connecting bring-your-own-cloud (BYOC) VPS instances and deploying with the signed-in Creator session.
- Added VPS installation, connection checks, cleanup, storage reporting, and cache cleanup controls.
- Added deployment progress and logs, cancellation during deployment, and confirmation that the Runner stopped the deployment.
- Added automatic MPS packaging and upload as part of cloud deployment.
- Added dependency installation and WebApp builds based on project manifests. Local debug hooks route MPS installs through Studio WebREPL.

## 0.1.2

- Updated the macOS CI runners used to build release installers.

## 0.1.1

- Configured Electron installer builds to leave publishing to the release workflow.

## 0.1.0

- Released PixelMug Studio for local development and debugging of Bubble Bots, optional WebApps, and on-device MicroPython code.
- Added Bubble account sign-in, Bot token configuration, device bindings, MPY deployment, and a unified runtime log view.
- Added a LAN gateway for testing WebApps from the Bubble App.
- Added English and Chinese interface options, Windows desktop installers, and macOS DMG packages.
