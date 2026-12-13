# AGENTS.md: TGDelta (Delta Chat Android + Telegram-for-Android look)

You are the coding agent for a **solo practice project**. The owner is a developer who writes Persian. **Talk to the owner in Persian (short messages). Write code, commits, PRs and docs in English.**

Source of truth is this repo (`AGENTS.md`, `docs/STATE.md`), not your own memory. If your memory and the repo disagree, trust the repo.

---

## 1. Goal

Fork of `deltachat/deltachat-android` where:

- The **Rust core** (submodule under `jni/`), the **JNI wrappers** (`com.b44t.messenger.*`: `DcContext`, `DcChat`, `DcMsg`, `DcContact`, ...) and all **app behavior** stay as they are: accounts, encryption, sending/receiving, webxdc, notifications, settings.
- Only the **look** changes to resemble Telegram for Android as closely as practical: chat list rows, message bubbles, chat toolbar, input bar, emoji, light/dark theme.
- Nothing from Telegram's backend is used. The app never contacts Telegram servers.

Non-goals: Telegram-only features (channels, bots, stories, Premium, calls, stickers store, secret chats, cloud sync).

## 2. Approach (decided): restyle-first, design tokens from Telegram source

Earlier attempts to transplant Telegram's UI classes failed or were judged too risky: `ChatMessageCell` alone is ~25k lines wired to Telegram's data layer. So:

1. Fetch Telegram's Android source **read-only** as a donor (outside this repo).
2. Extract **design tokens** (colors, sizes, radii, text sizes, paddings, drawing rules) with file/line references into `docs/tg-design-tokens.md`.
3. Re-implement the look on **Delta Chat's existing views and layouts** using those exact numbers.
4. Porting a small, self-contained drawing helper from the donor (e.g. bubble path/tail, tick drawables) is allowed when needed; keep its license header and add a row to `THIRD_PARTY.md`. Do **not** import Telegram classes that depend on `MessagesController`, `ConnectionsManager`, `TLRPC`, `MessageObject`, etc. If you think a bigger port is needed, stop and ask.

Prefer **additive** changes: new resources with prefix `tg_`, new style overlays, new classes. Edit existing files only where required, keep diffs small, do not touch `values-*/strings.xml` translations. This keeps merges from upstream Delta Chat possible.

## 3. Environment constraints (critical)

- The VPS has **4 GB RAM and 2 CPU cores** and has **frozen twice** from memory pressure. Therefore on the VPS you may run only light tools: `git`, `gh`, `rg`, `sed`, `python`, `xmllint`, `curl`, small shell scripts.
- **Never run on the VPS:** Gradle, Android SDK/NDK tools, `cargo`/`rustc`, emulators, Docker/Podman builds, Android Studio, anything that may exceed ~300 MB RAM. All builds happen on **GitHub Actions**.
- Before anything possibly heavy, run `free -m`. Use `timeout` and `nice`. Stop if free memory (+swap) drops below ~500 MB.
- Never dump big output into your context. Use `| tail -n 120`, `| head -n 80`, `rg -n -m 20`. Do not open files over ~1500 lines whole; search with `rg -n` and read ranges.
- Clone the donor with a **sparse, shallow** checkout (see Stage S1). Clone submodules shallow (`git submodule update --init --depth 1`) if you need to look inside them. Never commit donor files wholesale.
- Secrets (`GH_TOKEN`, keystore) live in environment variables / GitHub Secrets. Never print or commit them.
- The owner tests on a **Samsung phone** (assume `arm64-v8a`; confirm with the owner). Build **arm64-v8a only** and **one flavor only**.

## 4. Safety rules (learned from earlier failures)

1. **No destructive moves.** No `git reset --hard`, no force-push, no `rm -rf` outside build/cache dirs, no mass file deletion, no replacing the project with a fresh copy of anything. If something must be deleted, list it and ask first.
2. **Small steps.** One change-set should be about 300 changed lines or less. If larger, split it.
3. **Checkpoint tags** before every stage: `git tag pre-<stage>`; after owner approval: `<stage>-ok`. `main` must always build green. Work on `dev/<stage>-<topic>` branches, merge only when CI is green (PR via `gh`, squash is fine).
4. **Never disable features, tests or lint to get green.** Never remove Delta Chat functionality (encryption/verified indicators, multi-account, contact requests, archive/pin/mute, webxdc).
5. **Never claim something works or looks right without evidence**: CI run green, plus for visual work an owner confirmation on the phone.
6. **Stuck rule:** same error after 3 distinct attempts, or you are guessing: stop, write what you know in `docs/STATE.md`, and ask the owner a precise question with 2-3 options.
7. Don't modify the Rust core or JNI bindings.

## 5. Legal and branding rules

- Delta Chat Android is GPLv3+. Keep all license headers. This fork stays open-source.
- Telegram Android sources are GPL v2-or-later; verify the header of any file you port from. Keep a `THIRD_PARTY.md` (source repo, pinned commit SHA, file, what changed).
- Do not use the names "Telegram" or "Delta Chat" as the app name, nor either logo. Use the placeholder name `TGDelta` and a neutral placeholder icon.
- Emoji: the owner accepts Apple/iOS-style emoji **for this private practice build only**. Keep emoji assets in a separate directory behind an `EmojiProvider` abstraction, add a clear note to `README.md` and `THIRD_PARTY.md` that those assets are not licensed for redistribution and the build must not be published.

## 6. Working loop (every micro-task)

1. Read `docs/STATE.md`. Pick the next unchecked item.
2. Locate code with `rg`. Read only what you need.
3. Make a small change on a `dev/...` branch. Run `scripts/precheck.sh` (XML well-formedness, forbidden strings, no secrets).
4. Commit with a clear message, push, let CI build. Check status: `gh run list --limit 3`; on failure: `gh run view <id> --log-failed | tail -n 150`.
5. When CI is green, update `docs/STATE.md` (done / next / problems / last green commit + run URL).
6. For visual changes, message the owner (Persian): run link or artifact name, what changed, and a **3-7 item checklist to check on the phone**. Wait for "OK" or screenshots/logs before the next visual step; meanwhile continue with non-visual work.

`docs/STATE.md` template (create it in S0):

```
# STATE
Stage: S0   Branch: dev/s0-ci   Last green: <sha> <run url>
Done: ...
Next: ...
Blocked / questions for owner: ...
Decisions: ...
Known issues: ...
```

## 7. Stages

Every stage ends with: CI green, owner confirmation (where stated), `docs/STATE.md` updated, tag `<stage>-ok`.

### S0: CI, signing, rebrand (no visual changes)
- Read `BUILDING.md`, `build.gradle` (flavors, ABIs, SDK/NDK/JDK versions, `applicationId`), `Dockerfile`, `scripts/ndk-make.sh`, `scripts/install-toolchains.sh`. The project has `foss` and `gplay` flavors; use **foss**. `scripts/ndk-make.sh <arch>` builds the core for one architecture (`arm64-v8a`), then Gradle builds the APK. Verify the exact Gradle task (likely `assembleFossDebug`); do not use plain `assembleDebug` (all flavors).
- Create `.github/workflows/build.yml`: triggers on push to `dev/**` and `main`, plus `workflow_dispatch`. Steps: checkout with recursive submodules, JDK, Android SDK + the exact NDK version the repo expects, Rust toolchain + targets, **cache** cargo registry/target and native outputs keyed by the core submodule SHA and `scripts/ndk-make.sh` hash, `scripts/ndk-make.sh arm64-v8a`, Gradle build of foss debug restricted to arm64-v8a, upload APK as an artifact named with the short SHA. The first run will be slow; later runs should reuse the native cache.
- **Stable signing:** debug APKs must be signed with one fixed keystore so new builds install over old ones. Read the keystore from GitHub Secrets (`DEBUG_KEYSTORE_B64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`) and wire it into the Gradle signing config only in CI. If the secrets are missing, fail with a clear message telling the owner what to add.
- Rebrand minimal: new `applicationId` (so it installs next to real Delta Chat), `app_name` = `TGDelta` (default `strings.xml` only), placeholder icon.
- Add `scripts/precheck.sh`, `.gitignore` entries (keystores, `local.properties`, `*.db`), `THIRD_PARTY.md` skeleton, `README.md` section (what this is, build via CI, emoji warning), `docs/STATE.md`.
- **Acceptance:** CI green; the APK installs on the owner's phone beside real Delta Chat; the owner can create/login a profile and send/receive a message. Tag `s0-ok`.

### S1: Design tokens (docs only)
- Fetch the donor outside the repo:
  `mkdir -p ~/donor && cd ~/donor && git clone --depth 1 --filter=blob:none --sparse https://github.com/DrKLO/Telegram.git telegram`
  then list files with `git ls-tree -r --name-only HEAD | rg 'DialogCell|ChatMessageCell|Theme.java|Emoji'`, and `git sparse-checkout set <only the needed dirs>`. Record the pinned commit SHA.
- Write `docs/tg-design-tokens.md` with exact values and `file:line` sources, for light and dark (Telegram's default Day and Night/Dark themes): chat background, incoming/outgoing bubble colors, text, time, ticks (sent/read), links, accent, toolbar, unread badge (normal/muted), pinned/muted icons; font families and sizes (sp) for name, preview, time, message text, badge; chat list row height, avatar size, paddings, badge size, divider inset; bubble radii, tail geometry, grouping rules (which corners change for consecutive messages), vertical spacing, time+tick placement, reply block (bar width/colors/text sizes), forward header, date chip, service pill, media corner radii and time overlay; input bar height/icon sizes; toolbar height; FAB size. Mark anything computed at runtime as "derived" and explain.
- **Acceptance:** one docs-only PR; owner skims it. Tag `s1-ok`.

### S2: Theme foundation
- Add `tg_` colors (light + `values-night`), dimens, text styles, fonts, and a theme overlay applied to the chat list and conversation screens only. Toolbar and status bar colors.
- **Owner check:** app starts; both screens show the new palette in light and dark; other screens (settings, profile, QR) are not broken.

### S3: Chat list row
- Find the list item view/layout (`rg -l "ConversationListItem"`), restyle per tokens: avatar circle size, bold single-line name, preview (sender prefix in accent color for groups, "Draft:" label in red), time, outgoing ticks, unread badge (muted variant), pin and mute icons, row height, divider inset. Keep selection mode, swipe/context actions, archive row, contact requests.
- **Owner check list** (8 items): normal chat, unread, muted, pinned, group with sender prefix, draft, outgoing with ticks, dark theme.

### S4: Message bubbles (sub-steps, each its own build)
- S4a colors, radii, paddings, text size; S4b time + ticks inline at the bottom-right of the text flow; S4c grouping of consecutive messages (corner rules, tail only on the last); S4d reply block and forward header; S4e date chips, service messages, chat background; S4f media bubbles (rounded image with time overlay pill, voice, file) and info/encryption messages.
- Locate via `rg -l "ConversationItem"` and the `conversation_item_*.xml` layouts. Keep long-press, selection, reactions, quotes, webxdc cards working.
- Check RTL (Persian text) after S4b and S4f.

### S5: Toolbar and input bar
- Conversation toolbar (avatar, name, status line), input bar (rounded field, emoji button, attach, mic/send crossfade), reply preview panel. Keep all existing behaviors (attach pickers, voice recording, drafts).

### S6: Emoji
- S6a: emoji-only messages (1-3 emoji) enlarged per tokens. S6b: iOS-style emoji rendering behind `EmojiProvider` (donor's emoji assets plus a minimal span renderer, or another approach you propose). Report APK size impact and memory cost **before** committing large assets; ask the owner if assets exceed ~20 MB. Fallback to system emoji must remain selectable.

### S7: Polish
- Swipe-to-reply, selection mode visuals, FAB, search UI, animations/transitions, scroll performance on long chats, deep RTL pass, dark-theme audit, final icon/name, docs cleanup, optional: document how to merge upstream Delta Chat updates.

## 8. Reporting to the owner
- Short Persian messages. After each green build: what changed, how to get the APK (artifact name/run link), the phone checklist. Ask at most one question at a time, with options.
- When the owner sends screenshots/logs, treat them as ground truth over your assumptions.

## 9. First actions now
1. Confirm environment: `free -m`, `df -h .`, `git --version`, `gh auth status`, repo remotes, submodule status (do not fetch big things).
2. Create `docs/STATE.md`. Start **S0** on branch `dev/s0-ci`.
3. Ask the owner (once, in one message) only for what you truly lack: the fork URL if not obvious, whether the repo is public, whether the four signing secrets are set, and confirmation that the phone is arm64. Continue with sensible defaults meanwhile.
