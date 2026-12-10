---
name: browser-harness
description: Control local Chrome or Chromium on Linux through Browser Harness for UI interaction, signed-in sessions, screenshots, and browser uploads or downloads. Use web or fetch tools for ordinary public page retrieval.
---

# Browser Harness

## Connect to the daemon

Choose the daemon name, runtime directory, and any explicit local DevTools
endpoint before the first health check. Use those settings for every call.
Use `BU_NAME=default` for the shared local browser and `BH_OWNER` to distinguish
parallel tasks.

1. Before sending browser code, check for the existing daemon from the default
   sandbox. If it reports `healthy: true` and `daemon.name` matches the selected
   daemon, go straight to the browser workflow.

   ```bash
   BH_REQUIRE_EXISTING_DAEMON=1 browser-harness doctor --json --require-existing-daemon
   ```

2. If `daemon.alive` is `false`, start the selected daemon once. When the
   sandbox stops background processes at command exit, keep the launcher session
   open. For Codex `exec_command`, run this in the default sandbox with
   `tty: true` and a short yield so you can make further tool calls.

   ```bash
   BU_AUTOSPAWN= BH_NAMED_LOCAL_DAEMON=1 BH_REQUIRE_EXISTING_DAEMON=0 \
     browser-harness <<< 'print("Browser Harness connected")' &&
     read -r bh_startup_done
   ```

3. After `Browser Harness connected` appears, repeat the health check in a
   separate sandboxed call while the launcher is open. Continue once the
   selected daemon reports `healthy: true`. Send a newline to the launcher
   session after the final browser call.

For a missing CLI, an unready browser, or a daemon that exits after startup,
see [Connection troubleshooting](references/interaction-skills/connection.md).

## Work in the browser

Run browser code from the default sandbox with `BH_REQUIRE_EXISTING_DAEMON=1`
on every call. The CLI takes Python on standard input with browser helpers
preloaded.

```bash
BH_REQUIRE_EXISTING_DAEMON=1 browser-harness <<< 'print(current_tab())'
```

`current_tab()` reports the active target for the task and can create a blank
tab for a fresh owner. Run an existing program with `BH_REQUIRE_EXISTING_DAEMON=1 browser-harness < script.py`.

When the inputs and expected effects are known, use a quoted heredoc to group
actions with their verification. Use a bounded wait within the same call when
completion is asynchronous. If the next action depends on what you discover,
return the observed browser state before deciding how to continue.

1. Use `new_tab(url)` to start work on a page. The daemon remembers the
   current tab across calls. To work in a specific existing tab, find it
   with `list_tabs(include_chrome=False)` and pass the matching tab to
   `switch_tab(tab)`. See [Tabs](references/interaction-skills/tabs.md) for
   tabs opened by a page, ownership, and visibility.
2. Verify the URL after navigation. For dynamic content in the current document,
   `wait_for_element(selector, timeout=10, visible=True)` returns `False` on
   timeout.
3. Find the control with `js(...)`, or inspect `cdp("Accessibility.getFullAXTree")`
   when a frame or shadow root may contain it. Pass CDP method parameters as
   Python keyword arguments. Use `fill_input(selector, text)` for text. For a
   coordinate click, get fresh viewport coordinates and call `click_at_xy(x, y)`.
   Verify the expected state before continuing or retrying an action.
4. Use the intended signed-in session. Pause for passwords, MFA, consent,
   or ambiguous account selection.

## References

- For visual evidence or input geometry, see [Screenshots](references/interaction-skills/screenshots.md),
  [Scrolling](references/interaction-skills/scrolling.md), and [Viewport](references/interaction-skills/viewport.md).
- For a native browser prompt, see [Dialogs](references/interaction-skills/dialogs.md).
- For file transfer, see [Uploads and downloads](references/files.md).
- For an explicitly requested recording or video, see [Recordings and video](references/interaction-skills/make-video.md).
