# Telegram Android design tokens (S1)

Reference tokens for restyling DeltaCat on top of Delta Chat's existing views.

All values below are copied from Telegram-for-Android source, **read-only**, at

- repo: `https://github.com/DrKLO/Telegram`
- commit: `4a0740dc2a41e53bbb563eee9dafdcf3999bb8d7` (shallow clone, donor kept
  outside this repository as `/root/donor/telegram`)

Nothing from Telegram's runtime is imported: only numbers and color values.
License/attribution note lives in `THIRD_PARTY.md`.

---

## 1. Where the values come from

| Source | What it provides | File |
| --- | --- | --- |
| `day.attheme` | shipped default **day** palette (day theme, base commit) | `TMessagesProj/src/main/assets/day.attheme` |
| `night.attheme` | shipped default **night** palette | `TMessagesProj/src/main/assets/night.attheme` |
| `ThemeColors.createDefaultColors()` | day defaults for keys not present in the attheme files (list rows, muted badge, service text, etc.) | `TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ThemeColors.java` |
| `Theme.java` | paint setup (text sizes, typefaces), key constants, fallbacks | `.../ui/ActionBar/Theme.java` |
| `SharedConfig.java` | message text size, bubble radius | `.../messenger/SharedConfig.java` |
| `DialogCell.java` / `ChatMessageCell.java` / `ChatActivityEnterView.java` | layout metrics | `.../ui/Cells/*.java`, `.../ui/Components/ChatActivityEnterView.java` |

`.attheme` files are plain `key=<signed int32 ARGB>` lines. Negative values are
int32 with alpha `0xFF` (e.g. `-0x000F0F10` = `0xFFF0F0F0`). Every hex below is
already converted to `#AARRGGBB`; drop the leading `FF` for opaque colors.

Values marked **(fallback)** are absent from the attheme assets and are taken
from `ThemeColors.createDefaultColors()`. Values marked **(derived)** are
computed at runtime in `Theme.java` (accent blending, `blendOver`); they cannot
be read as constants — see §6.

---

## 2. Global / chrome

| Token | key | Day | Night |
| --- | --- | --- | --- |
| toolbar background | `actionBarDefault` | `#FFFFFFFF` | `#FF232326` |
| toolbar title | `actionBarDefaultTitle` | `#FF333333` | `#FFFFFFFF` |
| toolbar subtitle | `actionBarDefaultSubtitle` | `#FF79817E` | `#73F2F2F2` |
| toolbar icons (back, search, menu) | `actionBarDefaultIcon` | `#FF404E56` | `#FFFFFFFF` |
| window background (behind list) | `windowBackgroundWhite` | `#FFFFFFFF` **(fallback)** | `#FF181819` |
| list divider | `divider` | `#FFE6E6E6` | `#FF000000` |
| selected row | `windowBackgroundWhiteBlueText2` **(derived, accent)** | accent blue | accent blue |

Reference lines: `day.attheme:213/201/60/66`, `night.attheme:361/1/2/115`.
Toolbar height/spacing is layout-level in `ActionBar/ActionBar.java` and was
not reduced to constants in this pass (TBD when the toolbar is replaced).

## 3. Chat list (dialog rows)

Row layout constants — `DialogCell.java`:

| Metric | Value | Reference |
| --- | --- | --- |
| avatar diameter | `52dp` | `DialogCell.java:2536`, `:4023` |
| unread badge height | `20.666dp` | `DialogCell.java:1289` (`BADGE_SIZE`) |
| badge horizontal text padding | `6.333dp` | `DialogCell.java:1290` |
| row height | not a constant in `DialogCell`; set by the list adapter in `DialogsActivity` (TBD when the row is restyled) | — |

Text:

| Token | Size | Weight | Color key (day/night above) | Ref |
| --- | --- | --- | --- | --- |
| row name | `17dp` (`16dp` compact) | bold | `chats_name` | `DialogCell.java:1311`, `:1316` |
| row preview | `16dp` (`15dp` compact) | regular | `chats_message` | `DialogCell.java:1313`, `:1318` |
| group sender prefix in preview | same as preview | bold | `chats_nameMessage` | `Theme.java:7662` area |
| row time / date | `12dp` | regular | derived from `chats_name` palette | `Theme.java:7641` |
| archive title | `13dp` | bold | `chats_archiveText` | `Theme.java:7646` |
| badge counter text | `12dp` | regular | `chats_unreadCounterText` | `Theme.java:7539` |

Colors:

| Token | key | Day | Night |
| --- | --- | --- | --- |
| row name | `chats_name` | `#FF1A1D21` **(fallback)** | `#FFF1F1F1` |
| row preview | `chats_message` | `#FF75787A` **(fallback)** | `#FF828282` |
| preview group sender prefix | `chats_nameMessage` | `#FF298ACF` **(fallback = TELEGRAM_COLOR_TEXT)** | `#FFEBEBEB` |
| preview attachment label ("Photo", "Voice message") | `chats_attachMessage` | `#FF2E8CCF` **(fallback)** | `#FF828282` |
| "Draft: " label | `chats_draft` | `#FAE32246` | `#D9FC474A` |
| unread badge | `chats_unreadCounter` | `#FF24AEF7` | `#FF399EF3` |
| unread badge, muted chat | `chats_unreadCounterMuted` | `#FFBEC3C7` **(fallback)** | `#FF454545` |
| badge text | `chats_unreadCounterText` | `#FFFFFFFF` **(fallback)** | `#FFFFFFFF` **(fallback)** |
| mute icon | `chats_muteIcon` | `#FFBDC1C4` **(fallback)** | `#FF555555` |
| pin icon | `chats_pinnedIcon` | `#FF919294` **(fallback)** | `#FF646464` |
| outgoing tick in row (sent) | `chats_sentCheck` | `#FF1A9FEF` | `#FF46ADF3` |
| outgoing tick in row (read) | `chats_sentReadCheck` | `#FF1A9CEF` | `#FF46ADF3` |
| FAB background | `chats_actionBackground` | `#FF51A2E8` | `#FF5EA0DB` |
| FAB pressed | `chats_actionPressedBackground` | `#FF368DE8` | `#FF70BCE6` |
| archive background | `chats_archiveBackground` | `#FF53A4F3` | `#FF4596D2` |

Badge shape: full pill — radius = `height / 2` (20.666dp / 2 ≈ 10.33dp), minimum
width = height for single digit.

## 4. Chat screen: bubbles

Geometry:

| Metric | Value | Reference |
| --- | --- | --- |
| bubble corner radius | `17dp` default, user-adjustable | `SharedConfig.java:320` (`bubbleRadius = 17`), `:613` |
| grouped corner (adjacent to a message from the same sender) | `0dp` | `ChatMessageCell.java:12015` (`radii[a*2] = 0`) |
| bubble pinned to bottom of screen | `min(5dp, bubbleRadius)` on bottom corners | `ChatMessageCell.java:12020` |
| tail | `6dp` notch on the sender side | `ChatMessageCell.java:12026` (`path.moveTo(... dp(6) ...)`) |
| text inset from bubble edge | `12dp` (`18dp` when the media bubble is pinned to the bottom edge and the time overlaps) | `ChatMessageCell.java:4939`, `:4947`, `:5016` |
| max bubble width / vertical gaps | computed in `ChatMessageCell` layout; not extracted in S1 | — |

Colors:

| Token | key | Day | Night |
| --- | --- | --- | --- |
| chat wallpaper | `chat_wallpaper` | `#FFFFFFFF` | `#FF0F0F10` |
| incoming bubble | `chat_inBubble` | `#FFF0F0F0` | `#FF1F2123` |
| incoming bubble, selected | `chat_inBubbleSelected` | `#FFEAEAEA` | `#FF314A61` |
| outgoing bubble | `chat_outBubble` | `#FF2D7ED5` | `#FF366CAF` |
| outgoing bubble, selected | `chat_outBubbleSelected` | `#FF4280D1` | `#FF4B7DAF` |
| incoming message text | `chat_messageTextIn` | `#FF000000` **(fallback)** | `#FFFAFAFA` |
| outgoing message text | `chat_messageTextOut` | `#FFFFFFFF` | `#FFFAFAFA` |
| incoming link | `chat_messageLinkIn` | `#FF127ACA` | `#FF79C4FC` |
| outgoing link | `chat_messageLinkOut` | `#FFFFFFFF` | `#FFAEDFFF` |
| incoming time | `chat_inTimeText` | `#FF939599` | `#FF7D7F81` |
| outgoing time | `chat_outTimeText` | `#FFC7E6FF` | `#FF94D3F6` |
| outgoing tick, sent | `chat_outSentCheck` | `#F5FFFFFF` | `#E1C9F0FF` |
| outgoing tick, read | `chat_outSentCheckRead` | `#F5FFFFFF` | `#E1C9F0FF` |
| incoming bubble shadow | `chat_inBubbleShadow` | `#001D3753` (transparent) | `#32000000` |
| outgoing bubble shadow | `chat_outBubbleShadow` | `#0009376C` (transparent) | `#32000000` |

Note: outgoing text is white on the blue bubble in the current default theme —
this is not the old green `#EFFDDE` look.

Text sizes — `Theme.java`:

| Token | Size | Ref |
| --- | --- | --- |
| message text | `SharedConfig.fontSize`, default `16dp` | `Theme.java:7780`, `SharedConfig.java:318` |
| message time / edited label | `12dp` | `Theme.java:7641` (`dialogs_timePaint`, same size class) |
| sender name inside group bubble | `14dp` (`smallerDp = (2*fontSize+10)/3`) bold | `Theme.java:7784` |
| reply / quote name | `14dp` bold | `Theme.java:7785` |
| reply / quote text | `14dp` | `Theme.java:7786` |
| forwarded-name | `14dp` bold | `Theme.java:7792` |

## 5. Chat screen: chrome and input bar

| Token | key | Day | Night |
| --- | --- | --- | --- |
| reply bar stripe (in / out) | `chat_inReplyLine` / `chat_outReplyLine` | `#FF3E91E0` / `#FFFFFFFF` | `#FF79C4FC` / `#FF7ECEFF` |
| reply author name (in / out) | `chat_inReplyNameText` / `chat_outReplyNameText` | `#FF3186DF` / `#FFFFFFFF` | `#FF79C4FC` / `#FF9FD9FF` |
| forwarded author name (in / out) | `chat_inForwardedNameText` / `chat_outForwardedNameText` | `#FF3083DA` / `#FFFFFFFF` | `#FF77BCFC` / `#FFACDDFF` |
| service pill background | `chat_serviceBackground` | `#F4FFFFFF` | `#96373737` |
| service pill text | `chat_serviceText` | `#FF383838` | `#FFFFFFFF` **(fallback, unverified for night)** |

Reply block: stripe width `3dp`, stripe height = quote height, name and text
`14dp`, quote text color = message text color at 100% (name uses the tokens
above).

Input bar — `ChatActivityEnterView.java`:

| Metric | Value | Reference |
| --- | --- | --- |
| text field row height | `44dp` (`DEFAULT_HEIGHT`) | `ChatActivityEnterView.java:10840` |
| button sizes / field radius | layout-level in `ChatActivityEnterView`; not reduced to constants in S1 | — |

## 6. Derived values (must be computed, not copied)

These are recalculated in `Theme.createCommonSettings()` /
`setColorToGrayBlueScheme`-style helpers and depend on the accent color and
theme lightness:

- selected/active tints (`chat_inBubbleSelected`, `chat_outBubbleSelected`,
  row highlight) — accent blended with bubble color;
- link colors inside bubbles (`chat_messageLinkIn/Out`) when accent changes;
- `chat_serviceBackground` alpha over wallpaper in night theme;
- alpha variants for pressed states (`chats_actionPressedBackground` at 90%
  alpha), ripple colors (`listSelectorSDK21`, ~12% alpha of accent);
- media placeholder tints (`chat_inMediaIcon`, `chat_outMediaIcon`).

DeltaCat does not need to reproduce accent-blending math in S1/S2; use the fixed
day/night constants above with the default accent and revisit only if the owner
wants accent switching.

Accent itself: `chat_messagePanelSend` `#FF229AF0` (`day.attheme:96`,
`night.attheme:158` — identical in both), voice-record background
`chat_messagePanelVoiceBackground` `#FF3799E7` day / `#FF448BCC` night
(`day.attheme:56`, `night.attheme:95`).  DeltaCat maps it to `tg_accent` and
re-points `delta_accent`, `delta_accent_darker`, `delta_primary_lite` and the
send-button drawables at it; `delta_primary` (dark chrome: notification LED,
action-mode bar) deliberately stays.

## 7. How these map onto Delta Chat views

| Telegram token group | Delta Chat target (this fork) |
| --- | --- |
| chat list row (§3) | `ConversationListFragment` list item — `res/layout/conversation_list_item_view.xml`, adapter `ConversationListAdapter` |
| bubble geometry + colors (§4) | `res/layout/conversation_message.xml` / `MessageView`, `dc_messenger` bubble drawables (`res/drawable/chat_bubble_*`) |
| toolbar (§2) | `ConversationActivity` / `ConversationListActivity` `Toolbar` + `res/values/styles.xml` theme overlay |
| input bar (§5) | `ConversationActivity` input container (`res/layout/conversation_activity.xml`, `components.InputView`) |
| date chip / service pills | `ConversationItemFooterView` / `dc_update_*` layouts |

Implementation rule for later stages (from `AGENTS.md` §2): add `tg_`-prefixed
resources/styles, edit existing files only where unavoidable, keep diffs small.

## 8. Verification status

- Colors: extracted mechanically from `day.attheme` / `night.attheme` /
  `ThemeColors.java` at the pinned commit (script output checked into the
  session log, not the repo).
- Sizes: read from named constants / reference lines listed per row.
- Not verified at runtime on device: Telegram's own rendering of the same
  commit (no emulator allowed on the VPS). Values are source-of-truth, not
  screenshots.
- Derived values in §6 are documented as derived; they are **not** numerically
  confirmed.
