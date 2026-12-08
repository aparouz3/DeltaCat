# Feature map

This is the honest feature matrix for the fork. "Wired" means the screen is
connected to Delta Chat data and has been exercised on a device. "Shell" means
the Telegram screen is present but still reads Telegram state. "Planned" means
the mapping has not been implemented.

| Telegram surface | Source of truth | State |
|------------------|-----------------|-------|
| Launcher (`LaunchActivity`) | `ApplicationManifest` + bootstrap | **Wired** — installs and starts on device |
| Theme (`Theme.TMessages`) | `tgui` resources | **Wired** — Telegram light/dark resources |
| Chat list (`DialogCell`) | Delta Chat chat list | **Shell** — cells render; data source is still Telegram's `MessagesController` |
| Chat view (`ChatActivity` / `ChatMessageCell`) | Delta Chat messages | **Shell** — UI exists; message binding pending |
| Composer (text, attach) | Delta Chat `send_msg` RPC | **Planned** |
| Contacts (`ContactsActivity`) | Delta Chat contacts | **Shell** |
| Profile (`ProfileActivity`) | Delta Chat contact/profile | **Shell** |
| Settings (`SettingsActivity`) | Delta Chat settings | **Shell** |
| Account setup (`LoginActivity`, QR) | Delta Chat account API | **Planned** — needs routing from Telegram onboarding |
| Notifications | Delta Chat foreground service | **Planned** — Telegram push path is GMS-based and must stay off |
| Calls | not supported | **Out of scope** — no Telegram VoIP stack |
| Stories / Stars / Wallet / Premium | not supported | **Out of scope** — donor code compiles but is not wired |

## Bridge layers

1. **Singletons** — `ApplicationLoader.tgdeltaBootstrap()` installs the
   application context, main-thread handler and GMS-free providers.
2. **Navigation** — `LaunchActivity` is the only launcher; Delta Chat deep
   links route through `.RoutingActivity`.
3. **Data** — Delta Chat exposes accounts/chats/messages through its existing
   Java API and JSON-RPC client. The bridge should adapt those objects to the
   shapes Telegram cells expect, not copy Telegram's `MessagesController` state.
4. **Actions** — send, delete, mark-read, pin and attachment handlers map to
   Delta Chat RPC calls.
5. **Guards** — every call into an absent Telegram subsystem (native libs,
   push, billing, location) is a `TGDELTA:` guard; see
   [`architecture.md`](architecture.md#guard-policy-tgdelta).

## Acceptance criteria for the first usable build

- The Telegram chat list shows real Delta Chat chats.
- Tapping a chat opens the Telegram chat view with real messages.
- Sending a text message from the composer reaches the Delta Chat core.
- Account setup creates or imports a Delta Chat account without a Telegram
  login.
- The app never falls back to Delta Chat's own conversation list as the primary
  screen.
- `tools/dex_class_check.py` reports zero forbidden classes.
