---
name: herdr-desktop
description: Inspect or arrange spaces, tabs, panes and focus in the Herdr Desktop window. Skip background execution, remote job status and read-only terminal monitoring.
---

# Herdr Desktop

On the computer displaying the window, read `herdr-app --skill`.
Use `herdr-app ls` and `herdr-app status` to identify the current
space, tab, focused pane and overlays. Starting the app can raise a
window. Inspect the running instance without launching another one.

Use `herdr-app commands` for the installed command names and arguments.
Distinguish pane IDs from Core terminal addresses. Reuse the requested
terminal and preserve unrelated panes, focus and layouts. Create or
focus a tab only when requested. Recheck the layout and target after
each change. Avoid changing persistent settings for a one-time view.

For sudo, consult `auth:interactive-authentication` when available. A visible
pane grants no authority. Never observe or control the operator's private
terminal, even after the prompt closes.

For read-only monitoring of a non-sensitive job, use `hc attach --observe <address>` in a
separate terminal. A normal Desktop pane may accept input. For execution
or job state, consult `hc --skill`. Closing a pane and terminating a
program have different effects. Never restart Desktop or Core to refresh
a view.
