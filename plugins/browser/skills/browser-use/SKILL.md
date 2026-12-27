---
name: browser-use
description: >-
  Use the Browser Use CLI with a shared Browser Harness daemon to control
  an existing Chrome or Chromium profile on Linux, including a designated
  headless session, when native browser access is unavailable.
---

# Browser Use

Use the requested browser and profile. Prefer an available native extension
for ordinary tab work. A remote agent's local browser belongs to the remote
machine. Check the target before acting.

Follow [connection and daemon checks](references/interaction-skills/connection.md)
before the first interaction. In a network-restricted sandbox, check Unix
socket access first. A blocked connection can look like a stopped daemon.
Use `browser-harness` for the strict check
and local startup. Once ready, pipe Python to the official CLI with
`BH_REQUIRE_EXISTING_DAEMON=1 browser-use`. Keep the selected `BU_NAME`
and a stable `BH_OWNER` for the task. Use distinct owners for parallel work.
See `browser-use skill show` for helper signatures.

Keep telemetry and automatic recording off. Stay on the requested local
session. If it is unavailable, do not sign in to Browser Use Cloud, start
a cloud browser or substitute a temporary profile.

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
