<div align="center">

<img src="docs/images/deltacat-banner.svg" alt="DeltaCat — Delta Chat underneath. Telegram on top." width="100%" />

<br />

[![Status](https://img.shields.io/badge/status-pre--alpha-orange?style=for-the-badge)](#status)
[![Platform](https://img.shields.io/badge/platform-Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)](#build)
[![UI](https://img.shields.io/badge/UI-Telegram-2AABEE?style=for-the-badge&logo=telegram&logoColor=white)](#what-deltacat-is)
[![Core](https://img.shields.io/badge/core-Delta%20Chat-2E7D32?style=for-the-badge)](#architecture)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=for-the-badge)](LICENSE)

**Delta Chat underneath. Telegram on top.**

An Android messenger that keeps Delta Chat's email-based, end-to-end-encrypted
core and replaces its UI with the Telegram Android interface.
No Telegram account, server or network stack is involved.

[Status](#status) ·
[What it is](#what-deltacat-is) ·
[Architecture](#architecture) ·
[Build](#build) ·
[Docs](#documentation) ·
[Rules](#hard-rules)

</div>

> [!WARNING]
> **Pre-alpha.** The Telegram UI module compiles, a full APK builds, and the
> launcher starts on a real device. First-frame startup and the Delta Chat data
> bridge are still being stabilized. The [status table](#status) lists exactly
> what has been run — nothing here is aspirational.

## Status

| Area | Result | Evidence |
|------|--------|----------|
| `:tgui` — Telegram UI | Compiles: 2,232 Java files, 14,263 classes, 45 MB AAR | [`docs/phase2-green.md`](docs/phase2-green.md) |
| Full APK | `assembleFossDebug` succeeds, ~75 MB `arm64-v8a` build | `build/outputs/apk/foss/debug/` |
| Forbidden-library audit | 39,682 classes; **0** GMS / Firebase / Play Integrity / billing / Stripe / MLKit / mp4parser / aspectj / ads classes; no `libtmessages` | `tools/dex_class_check.py` |
| Device install | Installs and starts on Samsung SM-A546E (Android 16, arm64-v8a) | ADB logs |
| Startup | **In progress** — `LaunchActivity` is reached; asset/native guards still needed before the first usable screen | [`docs/architecture.md`](docs/architecture.md#known-startup-gaps) |

## What DeltaCat is

<table>
<tr>
<td width="50%" valign="top">

### 🛰️ Telegram UI

Chat list, chat view, drawer, profile, settings and theming vendored from
[DrKLO/Telegram](https://github.com/DrKLO/Telegram) at commit `3de37c8c`.

The screens people know from Telegram are the real UI of this app.

</td>
<td width="50%" valign="top">

### 🔐 Delta Chat core

Accounts, transport and encryption come from Delta Chat and the Rust
[`chatmail/core`](https://github.com/chatmail/core): email/chatmail logins,
Autocrypt and end-to-end encryption.

No phone number. No Telegram login.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🚫 No forbidden stack

No `libtmessages`, MTProto or TDLib. No GMS, Firebase push, Play Integrity,
billing, Stripe, MLKit or ad SDKs in the APK.

Those dependencies are `compileOnly` and verified absent on every build.

</td>
<td width="50%" valign="top">

### 🧩 A bridge, not a merge

Delta Chat's data model is exposed to Telegram screens through small,
identifiable `TGDELTA:` hooks — so donor edits stay reviewable and upstream
refreshes stay possible.

</td>
</tr>
</table>

## Feature direction

| Area | Intent |
|------|--------|
| Chat list | Telegram-style dialog cells fed by Delta Chat chats |
| Chat view | Telegram bubbles, media and composer bound to Delta Chat messages |
| Accounts | Delta Chat account setup, profiles and multi-account switching |
| Settings | Telegram settings shell with Delta Chat options behind it |
| Theming | Telegram light/dark themes and wallpaper, no Delta Chat branding |
| Safety | No Telegram servers, no GMS, no analytics, no billing |

The screen-by-screen state is tracked in [`docs/features.md`](docs/features.md).

## Architecture

```text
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

<details>
<summary><b>Bootstrap order and guard policy</b></summary>

<br />

`ApplicationContext.onCreate()` calls `ApplicationLoader.tgdeltaBootstrap(this)`
before any Telegram screen exists. The bootstrap installs the application
context, main-thread handler and GMS-free push/location/maps provider stubs.
Telegram screens are launched by `org.telegram.ui.LaunchActivity`; Delta Chat's
deep-link filters remain on `.RoutingActivity`.

Every call into a deliberately missing Telegram subsystem is wrapped in a
`TGDELTA:` guard: narrow catch, `TGDELTA:` log line, graceful degradation. The
guard never fakes a successful result.

The full map, including known startup gaps, is in
[`docs/architecture.md`](docs/architecture.md).

</details>

## Repository layout

```text
src/                      Delta Chat Android app + TGDELTA bridge
tgui/                     Vendored Telegram UI module (org.telegram.*)
jni/deltachat-core-rust/  Delta Chat core submodule (Rust)
docs/                     Architecture, feature map, phase reports
tools/                    Class-leak checks and vendor analysis
fastlane/                 Store metadata (fork branding)
```

## Build

### Requirements

- JDK 21
- Android SDK with platform 36 and NDK `27.0.12077973`
- Rust with the `aarch64-linux-android` target
- The core submodule checked out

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

The APK is written to `build/outputs/apk/foss/debug/`. On CI or a machine with
normal network access, pass `-PuseStandardRepos=true` so Gradle uses
`google()` and `mavenCentral()` instead of the local mirror list.

### Install

```bash
adb install -r build/outputs/apk/foss/debug/DeltaCat-foss-debug-2.64.0.apk
adb shell am start -n com.b44t.messenger.beta/org.telegram.ui.LaunchActivity
```

<details>
<summary><b>Windows-native core build</b></summary>

<br />

The current development machine has no MSYS/Nix environment, so the fork also
documents a native Windows recipe: Rust GNU toolchain, w64devkit GCC,
Git-for-Windows Perl, NDK wrappers and an OpenSSL build. It is a set of
workarounds for real failures, not a preference.

- [`docs/phase2-native-windows.md`](docs/phase2-native-windows.md) — toolchain
  recipe and failure chain
- [`BUILDING.md`](BUILDING.md) — upstream build details that still apply

</details>

## Verification

Rule: **never claim something works without running it.**

```bash
python tools/dex_class_check.py build/outputs/apk/foss/debug/DeltaCat-foss-debug-2.64.0.apk
```

A valid build shows **zero** classes from:

`com.google.android.gms` · `com.google.firebase` · `com.google.android.play` ·
`com.android.billingclient` · `com.stripe` · `com.google.mlkit` ·
`com.googlecode.mp4parser` · `org.aspectj` · `com.google.android.recaptcha` ·
`com.google.android.c2dm` · ad SDKs

and must not contain `libtmessages`.

Known allowed remainders, kept for Telegram UI compatibility:
`org.webrtc`, `androidx.media3`, `com.google.zxing`.

## Documentation

| Document | Purpose |
|----------|---------|
| [`docs/architecture.md`](docs/architecture.md) | Module map, bootstrap, bridge, guard policy, startup gaps |
| [`docs/features.md`](docs/features.md) | Screen-by-screen feature map and acceptance criteria |
| [`docs/phase2-green.md`](docs/phase2-green.md) | How `:tgui` reached a green compile |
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

See [`THIRD_PARTY.md`](THIRD_PARTY.md) for attribution and the
**non-distributable** warning for current artifacts.

## License

GPL v3 or later. See [`LICENSE`](LICENSE).

Copyright © DeltaCat contributors. Upstream copyright remains with the Delta
Chat and Telegram contributors.
