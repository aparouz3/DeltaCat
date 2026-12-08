# DeltaCat

**Delta Chat underneath. Telegram on top.**

DeltaCat is an experimental Android messenger that keeps Delta Chat's
email-based, end-to-end-encrypted core and replaces its UI with the Telegram
Android interface. Accounts, messages and encryption stay on Delta Chat's
chatmail/IMAP infrastructure — no Telegram account, server or network stack is
involved.

The project exists for one reason: **the app should look and feel like
Telegram while speaking Delta Chat's protocol.**

> **Status: pre-alpha.** The UI module compiles, a full APK builds, and the
> Telegram launcher starts on a real device. First-frame startup and the
> Delta Chat data bridge are still being stabilized. See
> [Verified state](#verified-state) for exactly what has been run.

---

## Verified state

Everything in this table was measured on a real build and device — see the
linked documents for raw numbers. Nothing here is aspirational.

| Area | Result | Evidence |
|------|--------|----------|
| `:tgui` (Telegram UI module) | Compiles: 2,232 Java files, 14,263 classes, 45 MB AAR | [`docs/phase2-green.md`](docs/phase2-green.md) |
| Full APK | `assembleFossDebug` succeeds, ~75 MB `arm64-v8a` build | `build/outputs/apk/foss/debug/` |
| Forbidden-library audit | 39,682 classes, **0** GMS / Firebase / Play Integrity / billing / Stripe / MLKit / mp4parser / aspectj / ads classes; no `libtmessages` | `tools/dex_class_check.py` |
| Device install | Installs and starts on Samsung SM-A546E (Android 16, arm64-v8a) | ADB logs |
| Startup | **In progress** — the Telegram launcher reaches `LaunchActivity`, but startup still needs asset/native guards before the first usable screen | [`docs/architecture.md`](docs/architecture.md#known-startup-gaps) |

## What DeltaCat is

- **Telegram UI, Delta Chat protocol.** `:tgui` vendors the Telegram Android
  UI (`DrKLO/Telegram`, commit `3de37c8c`) — chat list, chat view, drawer,
  settings, theming and cells. The app layer underneath is Delta Chat Android.
- **No Telegram network code.** The Telegram native stack (`libtmessages`),
  MTProto, TDLib and Firebase/GCM push are deliberately absent. All network
  traffic goes through the Delta Chat Rust core (`chatmail/core`).
- **Email/chatmail accounts.** Login uses Delta Chat accounts, not phone
  numbers. End-to-end encryption, Autocrypt and chatmail transport are provided
  by the core.
- **A bridge, not a merge.** Delta Chat's data model is exposed to Telegram
  screens through a small set of `TGDELTA:` hooks, so donor edits stay
  identifiable and upstream refreshes stay possible.

## Feature direction

| Area | Intent |
|------|--------|
| Chat list | Telegram-style dialog cells fed by Delta Chat chats |
| Chat view | Telegram message bubbles, media and composer bound to Delta Chat messages |
| Accounts | Delta Chat account setup, profiles and multi-account switching |
| Settings | Telegram settings shell with Delta Chat options behind it |
| Theming | Telegram light/dark themes and wallpaper, no Delta Chat branding |
| Safety | No Telegram servers, no GMS, no analytics, no billing |

The feature work is tracked in [`docs/architecture.md`](docs/architecture.md)
and the phase documents under [`docs/`](docs/).

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  :tgui — vendored Telegram Android UI                        │
│  LaunchActivity · ChatActivity · DialogCell · Theme · cells  │
└───────────────────────────┬──────────────────────────────────┘
                            │  TGDELTA bridge
┌───────────────────────────▼──────────────────────────────────┐
│  app — Delta Chat Android (Java)                             │
│  ApplicationContext · accounts · RPC · storage · intents     │
└───────────────────────────┬──────────────────────────────────┘
                            │  JNI
┌───────────────────────────▼──────────────────────────────────┐
│  chatmail/core — Rust (libdeltachat)                         │
│  IMAP/SMTP · chatmail · Autocrypt · E2EE · message store     │
└──────────────────────────────────────────────────────────────┘
```

The bridge is intentionally narrow:

- `ApplicationContext.onCreate()` bootstraps the Telegram singletons
  (`ApplicationLoader`, handler, GMS-free provider stubs) before any activity.
- Telegram screens are launched by `org.telegram.ui.LaunchActivity`; Delta
  Chat's deep-link filters remain on `.RoutingActivity`.
- Every call into a deliberately missing Telegram subsystem is wrapped in a
  `TGDELTA:` guard instead of shipping the subsystem.

Read [`docs/architecture.md`](docs/architecture.md) for the module map,
bootstrap order, guard policy and known startup gaps.

## Repository layout

```
src/                      Delta Chat Android app + TGDELTA bridge
tgui/                     Vendored Telegram UI module (`org.telegram.*`)
jni/deltachat-core-rust/  Delta Chat core submodule (Rust)
docs/                     Architecture, phase reports, build recipes
tools/                    Class-leak checks and vendor analysis scripts
fastlane/                 Store metadata (fork branding)
```

## Build

### Requirements

- JDK 21
- Android SDK with platform 36 and NDK `27.0.12077973`
- Rust with the `aarch64-linux-android` target (for the native core)
- The core submodule checked out:

```bash
git clone --recursive https://github.com/aparouz3/deltachat-android
# or, in an existing checkout:
git submodule update --init --recursive
```

### Standard build

```bash
./scripts/ndk-make.sh
./gradlew assembleFossDebug
```

The APK is written to `build/outputs/apk/foss/debug/`.

On CI or a machine with normal network access, pass
`-PuseStandardRepos=true` so Gradle uses `google()` and `mavenCentral()`
instead of the local mirror list.

### Windows-native build

The current development machine has no MSYS/Nix environment, so the fork also
documents a native Windows recipe: Rust GNU toolchain, w64devkit GCC,
Git-for-Windows Perl, NDK wrappers and an OpenSSL build. It is a set of
workarounds for real failures, not a preference:

- [`docs/phase2-native-windows.md`](docs/phase2-native-windows.md) — toolchain
  recipe and failure chain
- [`BUILDING.md`](BUILDING.md) — upstream build details that still apply

### Install

```bash
adb install -r build/outputs/apk/foss/debug/DeltaCat-foss-debug-2.64.0.apk
adb shell am start -n com.b44t.messenger.beta/org.telegram.ui.LaunchActivity
```

## Verification

Rule: **never claim something works without running it.** The audit tools are
in the repository:

```bash
# Count forbidden classes in a built APK's dex files
python tools/dex_class_check.py build/outputs/apk/foss/debug/DeltaCat-foss-debug-2.64.0.apk
```

A release of this fork is expected to show **zero** classes from:

`com.google.android.gms`, `com.google.firebase`, `com.google.android.play`,
`com.android.billingclient`, `com.stripe`, `com.google.mlkit`,
`com.googlecode.mp4parser`, `org.aspectj`, `com.google.android.recaptcha`,
`com.google.android.c2dm`, ad SDKs, and must not contain `libtmessages`.

Known allowed remainders (not on the forbidden list, kept for Telegram UI
compatibility): `org.webrtc`, `androidx.media3`, `com.google.zxing`.

## Documentation

| Document | Purpose |
|----------|---------|
| [`docs/architecture.md`](docs/architecture.md) | Module map, bootstrap, bridge, guard policy, startup gaps |
| [`docs/features.md`](docs/features.md) | Honest screen-by-screen feature map and first-build acceptance criteria |
| [`docs/phase2-green.md`](docs/phase2-green.md) | How `:tgui` reached a green compile |
| [`docs/phase2-closure.md`](docs/phase2-closure.md) | Vendor-closure measurements |
| [`docs/phase2-dependencies.md`](docs/phase2-dependencies.md) | Dependency and `compileOnly` decisions |
| [`docs/phase2-native-windows.md`](docs/phase2-native-windows.md) | Native Windows core build recipe |
| [`THIRD_PARTY.md`](THIRD_PARTY.md) | Vendored-code licenses and attribution |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Fork contribution rules |
| [`CHANGELOG.md`](CHANGELOG.md) | Fork and upstream changelog |

## Hard rules

1. **No Telegram network stack.** No `libtmessages`, MTProto, TDLib or
   Telegram account code in the APK.
2. **No forbidden SDKs.** GMS, Firebase/GCM, Play Integrity, billing, MLKit,
   Stripe, mp4parser, aspectj, cast and ad libraries must not ship.
3. **Donor edits stay small and tagged.** Every change inside `tgui/` is marked
   `TGDELTA:` with a reason. Prefer guards at the boundary over rewriting the
   donor.
4. **Verified, not claimed.** A feature is "done" only after it has been built
   and run on a device.
5. **Keep the Telegram look.** Showing Delta Chat's own screens as the primary
   UI defeats the purpose of the project.

## Credits

- **Telegram for Android** — UI source vendored from
  [DrKLO/Telegram](https://github.com/DrKLO/Telegram), GPL v2 or later.
- **Delta Chat Android** — app base, GPL v3 or later.
- **chatmail/core** — Rust messaging core, GPL v3 or later.

See [`THIRD_PARTY.md`](THIRD_PARTY.md) for the full attribution and license
audit, including the **non-distributable** warning for current artifacts.

## License

GPL v3 or later. See [`LICENSE`](LICENSE).

Copyright © DeltaCat contributors. Upstream copyright remains with the Delta
Chat and Telegram contributors.
