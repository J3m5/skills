---
name: browser-harness
description: >-
  Use Browser Harness for an existing local Chrome or Chromium profile on
  Linux, especially from the CLI when native browser access is unavailable.
---

# Browser Harness

Use the requested browser and profile. Prefer an available native extension
for ordinary tab work. A remote agent's local browser belongs to the remote
machine. Check the target before acting.

Follow [connection and daemon checks](references/interaction-skills/connection.md)
before the first interaction. Keep the same daemon and task owner. Send
Python on stdin with `BH_REQUIRE_EXISTING_DAEMON=1`. The installed
`browser-harness skill` describes its helpers.

Use `list_tabs(include_chrome=False)` before opening another page. Pass the
matching entry to `switch_tab(tab)`. Calling `current_tab()` first can create
a blank tab. Check the intended account and [tab ownership](references/interaction-skills/tabs.md).
Leave private authentication to the user.

Verify the resulting state before retrying. Check for a page-opened tab
when navigation appears to have failed.

- [File transfers and frame uploads](references/files.md)
- [Dialogs](references/interaction-skills/dialogs.md)
- [Screenshots](references/interaction-skills/screenshots.md), [scrolling](references/interaction-skills/scrolling.md) and [viewport](references/interaction-skills/viewport.md)
- [Recordings and video](references/interaction-skills/make-video.md) when requested
