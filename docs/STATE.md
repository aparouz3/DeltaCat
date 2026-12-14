# STATE

Stage: S6 — accent retinted
Branch: dev/s6-accent
Last green: 5c5cad3 — https://github.com/aparouz3/DeltaCat/actions/runs/49284568804
  (install test on the owner's phone passed: profile created, messages both ways)
EMPTY_STATE: no

## Done

- Fork examined; `:tgui` (vendored Telegram UI, 2,230 Java files) is parked:
  removed from `settings.gradle`, `implementation project(':tgui')` dropped from
  `build.gradle`, launcher activity and `ApplicationLoader.tgdeltaBootstrap(...)`
  call removed from `AndroidManifest.xml` / `ApplicationContext.java`.
  Sources preserved on branch `pre-s0-tgui-vendor`, tag `pre-s0`.
- `build.gradle`: `ABI_FILTER` property now drives `ndk { abiFilters }`
  (comma-separated; default all four ABIs, CI passes `arm64-v8a`).
- `build.gradle`: `signingConfigs.debug` reads `DC_DEBUG_STORE_PASSWORD`,
  `DC_DEBUG_KEY_ALIAS`, `DC_DEBUG_KEY_PASSWORD` when present (store file was
  already supported through `DC_DEBUG_STORE_FILE`).
- `build.gradle`: `foss` flavor gets `applicationId "app.delta.cat"`
  (debug → `app.delta.cat.beta`), so it installs beside real Delta Chat.
- App name is **DeltaCat** (owner decision after the S0 install test), not the
  `TGDelta` placeholder from AGENTS.md §5; `rootProject.name` matches.
- Rebrand: `app_name` → `DeltaCat` (default `strings.xml` only), neutral
  placeholder icon (`tools/gen_placeholder_icon.py`, no Telegram/Delta marks),
  README banner/badges cleaned, `rootProject.name` → `TGDelta`.
- `.github/workflows/build.yml`: foss debug, arm64-v8a, NDK r27, cached Rust
  core, fixed CI keystore from secrets, artifact `deltacat-<sha>-foss-debug`,
  plus a guard that fails if any `org.telegram.*` class reaches the APK.
- `.github/workflows/preview-apk.yml`: now builds `foss` (was `gplay`) with the
  same keystore. `build-tgui.yml`: dispatch-only, marked parked.
- `scripts/precheck.sh` (XML well-formedness, forbidden branding, secrets,
  `app_name`), `.gitignore` (+`*.jks`, `*.db`), `AGENTS.md`, this file.

- S1: `docs/tg-design-tokens.md` — day/night palette, bubble geometry, chat
  list and input bar metrics, extracted with file:line references from the
  Telegram donor at commit `4a0740dc2a41e53bbb563eee9dafdcf3999bb8d7`
  (donor stays outside the repo; nothing imported).
- S1: CI fix for `Code Format` — Spotless formatter engines (`greclipse` ->
  `dev.equo.ide:solstice`, `durian-swt.os`) were hit by a negative dependency
  cache; added a Maven Central mirror (`maven.aliyun.com/repository/public`)
  and bumped the Gradle cache namespace in that workflow.

- S6: accent `#FF229AF0` (`chat_messagePanelSend`) — `delta_accent`,
  `delta_accent_darker`, `delta_primary_lite` and the send-button circles are
  aliased to `tg_accent`/`tg_chat_link_*`, so switches, ripples, FAB, progress
  and "show full message" links follow. `delta_primary` (notifications,
  action-mode bar) left alone.
- S5: input bar at Telegram's 44dp row — panel padding 6→2dp vertical
  (2+40+2 = the 44dp `DEFAULT_HEIGHT`); quote/reply stripe 2.5→3dp.
- S4: action bar restyled — bar `#FFFFFF`/`#232326` with no elevation, title
  `#333333`/`#FFF`, subtitle `#79817E`/`#73F2F2F2`, icons `#404E56`/`#FFF`
  (`tg_actionbar_*`). Action-bar icons were white PNG/vector assets; tinted
  `tg_` copies (day `#404E56`, night white in `drawable-night-*dpi`) replace
  them in menus and in the `menu_*_icon` theme attrs. Status-bar icon
  appearance now follows the theme instead of being forced light.
- S3: bubbles restyled (radius 12→17dp; in/out bubble, primary text, footer time/tick and link colours wired to `tg_` tokens through the existing `conversation_item_*` theme attrs — the attrs still exist, only their values changed). Tail corner stays 0dp on the tail side; a real 6dp tail shape is deferred.
- S2: chat list row restyled with `tg_`-prefixed resources
  (`values/tg_colors.xml`, `values-night/tg_colors.xml`, `values/tg_dimens.xml`):
  avatar 48→52dp, name 16→17sp in `#1A1D21`/`#F1F1F1`, preview 14→16sp in
  `#75787A`/`#828282`, time/date 12sp in `#939599`/`#7D7F81`, 1dp divider
  `#E6E6E6`/`#000000`, unread badge recolored `#24AEF7`/`#399EF3` (muted
  `#BEC3C7`/`#454545`) via `colors.xml` aliases. Themes/attrs untouched, so
  upstream merges stay small.

## Next

- Out of scope so far: accent colour (`delta_primary`) still drives
  `colorPrimary`, FAB, checkboxes; a later stage can re-point it to the
  Telegram accent without touching layouts.
- Deferred: real Telegram tail (6dp) needs a new bubble drawable with a path
  triangle; grouped-side 0dp corner is already the tail side here.

## Blocked / questions for owner

- Confirm the phone is arm64-v8a (build assumes so). The first signed APK
  installed and messaged fine on it.

## Decisions

- Park `:tgui` instead of deleting it (AGENTS.md §2 is restyle-first); keep the
  tree in-repo for reference and on `pre-s0-tgui-vendor` for a real build.
- One flavor, one ABI in CI: `foss` + `arm64-v8a`.
- CI keystore is a project-owned PKCS12 (`tgdelta`, RSA 2048), generated once
  and stored only in the four repo secrets; APKs upgrade in place as long as
  the secrets are not rotated.
- `google-services` plugin stays applied project-wide (upstream behaviour), so
  `google-services.json` carries `app.delta.cat` / `app.delta.cat.beta` clients;
  no secrets there, only the public API key.
- Plugin resolution on CI maps `com.android.application` straight to
  `com.android.tools.build:gradle` and keeps Aliyun/Huawei Google mirrors as
  fallbacks: dl.google.com intermittently 502s on plugin marker POMs.
- Do not touch `values-*/strings.xml` translations; they still carry the old
  "DeltaCat" naming from an earlier rebrand commit.

## Known issues

- README body sections still describe "DeltaCat" (cosmetic, polish stage).
- `Code Format` (spotless) failed on `main` twice (run `49177203230` and one
  rerun); fix landed in S1 (mirror repo + cache namespace bump), to be
  confirmed by PR CI.
- APK is debug-signed and 27 MB; install, profile creation and messaging on the
  owner's phone are still unverified.
- `docs/phase2-*.md` describe the parked vendor approach; historical only.