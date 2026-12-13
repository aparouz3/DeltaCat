# STATE

Stage: S0 — CI, signing, rebrand (no visual changes)
Branch: dev/s0-ci
Last green: f1a91ce4 — https://github.com/aparouz3/DeltaCat/actions/runs/49168719665
  (artifact `tgdelta-f1a91ce4-foss-debug`, 27,136,264 B; signing keystore applied)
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
- `build.gradle`: `foss` flavor gets `applicationId "chat.tgdelta"`
  (debug → `chat.tgdelta.beta`), so it installs beside real Delta Chat.
- Rebrand: `app_name` → `TGDelta` (default `strings.xml` only), neutral
  placeholder icon (`tools/gen_placeholder_icon.py`, no Telegram/Delta marks),
  README banner/badges cleaned, `rootProject.name` → `TGDelta`.
- `.github/workflows/build.yml`: foss debug, arm64-v8a, NDK r27, cached Rust
  core, fixed CI keystore from secrets, artifact `tgdelta-<sha>-foss-debug`,
  plus a guard that fails if any `org.telegram.*` class reaches the APK.
- `.github/workflows/preview-apk.yml`: now builds `foss` (was `gplay`) with the
  same keystore. `build-tgui.yml`: dispatch-only, marked parked.
- `scripts/precheck.sh` (XML well-formedness, forbidden branding, secrets,
  `app_name`), `.gitignore` (+`*.jks`, `*.db`), `AGENTS.md`, this file.

## Next

- Owner: download the artifact from the green run and install it beside Delta
  Chat; create a profile, send and receive a message, report back.
- If the phone check passes: tag `s0-ok`, merge to `main`, start S1 (design
  tokens, docs only).

## Blocked / questions for owner

- Confirm the phone is arm64-v8a (build assumes so).
- Confirm the phone accepts the APK from the green run (install over old build
  not yet exercised: this is the first signed artifact).

## Decisions

- Park `:tgui` instead of deleting it (AGENTS.md §2 is restyle-first); keep the
  tree in-repo for reference and on `pre-s0-tgui-vendor` for a real build.
- One flavor, one ABI in CI: `foss` + `arm64-v8a`.
- CI keystore is a project-owned PKCS12 (`tgdelta`, RSA 2048), generated once
  and stored only in the four repo secrets; APKs upgrade in place as long as
  the secrets are not rotated.
- `google-services` plugin stays applied project-wide (upstream behaviour), so
  `google-services.json` carries `chat.tgdelta` / `chat.tgdelta.beta` clients;
  no secrets there, only the public API key.
- Plugin resolution on CI maps `com.android.application` straight to
  `com.android.tools.build:gradle` and keeps Aliyun/Huawei Google mirrors as
  fallbacks: dl.google.com intermittently 502s on plugin marker POMs.
- Do not touch `values-*/strings.xml` translations; they still carry the old
  "DeltaCat" naming from an earlier rebrand commit.

## Known issues

- README body sections still describe "DeltaCat" (cosmetic, polish stage).
- `Code Format` (spotless) workflow failed on `main` before S0; it only runs on
  `main`/PRs, so it will be re-checked when this branch is merged.
- APK is debug-signed and 27 MB; install, profile creation and messaging on the
  owner's phone are still unverified.
- `docs/phase2-*.md` describe the parked vendor approach; historical only.