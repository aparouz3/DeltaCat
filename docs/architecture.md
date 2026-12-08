# DeltaCat architecture

**Branch:** `feat/phase2-vendor-tgui`
**Status:** pre-alpha — UI module compiles, APK builds and installs; startup is
still being stabilized.

This document explains how the Delta Chat application and the vendored Telegram
UI are wired together, what the `TGDELTA:` edits do, and where the remaining
startup gaps are.

## Goals

1. **Telegram appearance.** `org.telegram.ui.LaunchActivity` is the launcher and
   the Telegram chat list, chat view, drawer, settings and theming are the
   primary UI.
2. **Delta Chat behavior.** Accounts, transport, encryption and message storage
   come from Delta Chat Android and its Rust core.
3. **No Telegram infrastructure.** No MTProto, no TDLib, no `libtmessages`, no
   Telegram account login, no GMS/Firebase push.

## Module map

| Module / path | Role |
|---------------|------|
| `:tgui` (`tgui/`) | Vendored Telegram Android UI (`org.telegram.*`), 2,232 Java files, own resources and `RecyclerView` fork |
| `src/main/java/org/thoughtcrime/securesms/` | Delta Chat app: `ApplicationContext`, accounts, RPC, storage, activities |
| `src/main/java/chat/delta/rpc/` | Generated JSON-RPC client for the Rust core |
| `jni/deltachat-core-rust/` | `chatmail/core` submodule producing `libdeltachat.a` and `libnative-utils.so` |
| `src/main/AndroidManifest.xml` | Single launcher: `org.telegram.ui.LaunchActivity`; Delta Chat deep links on `.RoutingActivity` |

`:tgui` has no manifest of its own. Its namespace is
`org.telegram.messenger`, and its theme (`Theme.TMessages`) is declared in
`tgui/src/main/res/values/styles.xml`.

## Bootstrap order

```
Android starts com.b44t.messenger.beta
  └─ ApplicationContext.onCreate()                     (Delta Chat)
       ├─ Delta Chat initialization continues
       └─ ApplicationLoader.tgdeltaBootstrap(this)      (TGDELTA)
            ├─ ApplicationLoader.applicationContext = app
            ├─ ApplicationLoader.applicationHandler   = main-thread Handler
            └─ ApplicationLoader.applicationLoaderInstance = GMS-free loader
  └─ org.telegram.ui.LaunchActivity.onCreate()
       ├─ Theme.createDialogsResources(...)
       ├─ Telegram fragments / chat list
       └─ guarded calls into absent subsystems
```

`tgdeltaBootstrap` exists because Telegram normally creates its singletons from
its own `ApplicationLoader` subclass, which this app does not install (Delta
Chat owns the `android:name` of `<application>`). It also installs stub
providers for push, location and maps so the donor code does not need GMS.

## Guard policy (`TGDELTA:`)

The donor tree is kept as close to upstream as practical. Where the Telegram UI
touches a subsystem that is intentionally absent, the call is wrapped in a
`TGDELTA:` guard rather than deleting the surrounding feature. Guards must:

- catch a narrow failure (`UnsatisfiedLinkError`, missing asset, `Throwable` at
  a task boundary) and degrade gracefully;
- log with the `TGDELTA:` prefix;
- never fabricate a successful result that would mislead the UI;
- be marked with a comment stating **why** the subsystem is absent.

Current guarded areas:

| File | Guard |
|------|-------|
| `ApplicationLoader.java` | Native library init skipped entirely; `native_setJava` only when `NativeLoader.loaded()` |
| `ConnectionsManager.java` | Native init/state/time/proxy/registration/test-backend calls |
| `MessagesController.java`, `MessagesStorage.java` | Test-backend native call; database open bails out cleanly |
| `DispatchQueue.java` | `Looper.loop()` wrapped so one failing task cannot kill the queue |
| `LaunchActivity.java` | Backup and translate setup |
| `IntroActivity.java` | All `Intro.*` native calls |
| `Theme.java` | Wallpaper blur falls back to the unblurred bitmap |
| `RLottieNative.java`, `ResLottieMeta.java` | Missing `lottie_meta.bin` / absent native lottie |
| `ApplicationContext.java` | Calls `tgdeltaBootstrap` and tolerates its failure |

Donor edits that are not guards (fork-API fixes required to compile against the
Delta Chat dependency set) are listed in
[`docs/phase2-green.md`](phase2-green.md#fork-api-edits-made-donor-files-touched).

## Dependencies

- Forbidden SDKs are `compileOnly` in `tgui/build.gradle`: they satisfy javac
  but contribute no classes to the artifact. This is verified on each APK with
  `tools/dex_class_check.py`.
- Telegram's own `androidx.recyclerview` fork is vendored inside `:tgui`
  because the UI calls fork-only overloads. The real AndroidX artifact is
  excluded to avoid duplicate classes.
- The Delta Chat core is built from `jni/deltachat-core-rust`; on the Windows
  development machine this requires the toolchain documented in
  [`docs/phase2-native-windows.md`](phase2-native-windows.md).

## Known startup gaps

These are the current blockers between "the launcher starts" and "the chat list
is usable". They are recorded so they are not mistaken for completed work.

| Gap | Symptom | Direction |
|-----|---------|-----------|
| Localization assets | `Localization.loadStringResBindings` throws `FileNotFoundException: string_resource_ids.bin` while `Theme.createDialogsResources` initializes `ScamDrawable` | Supply the generated asset or return empty bindings when absent |
| Native Lottie / gradient code | `No implementation found` paths after native init is skipped | Guard at each `org.telegram.ui` call site |
| Telegram data layer | Screens still expect Telegram `MessagesController` state | Bind dialog/message cells to Delta Chat chats and messages |
| Account flow | Telegram onboarding assumes a Telegram account | Route to Delta Chat account setup |
| Notifications | Telegram push path is GMS-based | Route through Delta Chat's foreground service/notifications |

## Design constraints

1. UI code may be copied from Telegram; network code may not.
2. Gradle dependency scope must keep forbidden classes out of the APK.
3. Every donor edit must be reversible and tagged, so a future upstream sync can
   re-apply the bridge mechanically.
4. The app must never fall back to Delta Chat's own conversation list as the
   primary screen — that defeats the project's purpose.
