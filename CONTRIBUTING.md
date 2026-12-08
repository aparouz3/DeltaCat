# Contributing to DeltaCat

DeltaCat is a fork of [Delta Chat Android](https://github.com/deltachat/deltachat-android)
with the Telegram Android UI vendored as the `:tgui` module. Contributions are
welcome as long as they respect the fork's two non-negotiables:

1. **The app must look and behave like Telegram.**
2. **No Telegram network code or forbidden SDKs may ship in the APK.**

Read [`README.md`](./README.md) and [`docs/architecture.md`](./docs/architecture.md)
before changing the UI bridge.

## Reporting bugs

Open an issue in this fork:
<https://github.com/aparouz3/deltachat-android/issues>

Include:

- Android version and device model
- DeltaCat version / commit
- Steps to reproduce
- `adb logcat` output, especially lines containing `TGDELTA`, `DeltaChat` or
  the crash stack trace
- A screenshot if the problem is visual

Remove personal data (addresses, message contents, keys) from logs before
posting.

Delta Chat core bugs (transport, encryption, database) may still be relevant
upstream, but report them here first so the fork's bridge can be ruled out.

## Contributing code

1. Fork the repository and create a branch named `<username>/<feature>` or use
   the existing phase branch when the change belongs to it.
2. Keep the change focused. Do not mix repo branding, build tooling and UI
   bridge work in one commit unless they are inseparable.
3. Run the build and, when the change affects runtime behavior, install and run
   it on a device before opening a PR.
4. Open a pull request against `feat/phase2-vendor-tgui` (or `main` once the
   phase branch is merged).

## Rules for the vendored Telegram tree

`tgui/` is third-party code. Treat it as a donor tree, not as ours:

- **Mark every edit.** Add a `TGDELTA:` comment with the reason. Unmarked edits
  make upstream refreshes unsafe.
- **Prefer guards over deletions.** If a Telegram subsystem is intentionally
  absent (native libs, GMS, billing, push), catch the failure at the boundary
  and degrade gracefully.
- **Do not add forbidden dependencies.** See the list below. If a Telegram
  class needs one to compile, use `compileOnly`; it must not appear in the dex.
- **Do not restore Telegram network code.** No `libtmessages`, MTProto, TDLib,
  Telegram account login or GMS push.
- **Keep license headers.** Do not strip copyright or license blocks from
  vendored files.

Document non-guard donor edits in [`docs/phase2-green.md`](./docs/phase2-green.md)
so they can be re-applied after an upstream sync.

## Forbidden in the APK

The following must have **zero classes** in a built APK:

- `com.google.android.gms`
- `com.google.firebase` / GCM / `com.google.android.c2dm`
- `com.google.android.play` (Play Integrity, app update, review)
- `com.android.billingclient`
- `com.google.mlkit`
- `com.stripe`
- `com.googlecode.mp4parser`
- `org.aspectj`
- `com.google.android.recaptcha`
- ad SDKs (`com.google.android.gms.ads`, `com.facebook.ads`, AppLovin, Unity
  Ads, ironSource, …)

And the APK must not contain `libtmessages*.so`.

Verify before opening a PR:

```bash
python tools/dex_class_check.py build/outputs/apk/foss/debug/*.apk
```

## Build and test

- [`BUILDING.md`](./BUILDING.md) — standard build
- [`docs/phase2-native-windows.md`](./docs/phase2-native-windows.md) — native
  Windows toolchain used on the current development machine

Formatting is enforced by Spotless:

```bash
./gradlew spotlessApply
```

## Commit style

Use short imperative subjects with a scope, for example:

```
tgui: guard Lottie calls when libtmessages is absent
app: bootstrap Telegram singletons before LaunchActivity
docs: rewrite README for the DeltaCat fork
```

State what was **verified** in the commit body (build, device, audit) and what
was not. Do not claim runtime behavior that has not been exercised.

## Code of conduct

Be direct about technical problems and respectful to people. Harassment,
personal attacks and disclosure of private data are not acceptable.
