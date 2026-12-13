# STATE

Stage: S0 — CI, signing, rebrand (no visual changes)
Branch: dev/s0-ci
Last green: none yet (first run of `build.yml` pending)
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

- Owner: add the four signing secrets (see below), then push `dev/s0-ci`.
- Verify first `Build foss debug APK` run is green; download the artifact and
  install on the phone beside Delta Chat: create a profile, send and receive a
  message.
- If green: tag `s0-ok`, merge to `main`, start S1 (design tokens, docs only).

## Blocked / questions for owner

- Are the four secrets set? `DEBUG_KEYSTORE_B64`, `KEYSTORE_PASSWORD`,
  `KEY_ALIAS`, `KEY_PASSWORD` (currently empty — the workflow fails loudly
  until they exist).
- Confirm the phone is arm64-v8a (build assumes so).

## Decisions

- Park `:tgui` instead of deleting it (AGENTS.md §2 is restyle-first); keep the
  tree in-repo for reference and on `pre-s0-tgui-vendor` for a real build.
- One flavor, one ABI in CI: `foss` + `arm64-v8a`.
- Do not touch `values-*/strings.xml` translations; they still carry the old
  "DeltaCat" naming from an earlier rebrand commit.

## Known issues

- README body sections still describe "DeltaCat" (cosmetic, polish stage).
- `Code Format` (spotless) workflow failed on `main` before S0; it only runs on
  `main`/PRs, so it will be re-checked when this branch is merged.
- `docs/phase2-*.md` describe the parked vendor approach; historical only.
