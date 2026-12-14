---
name: browse
description: >-
  Use Anomaly Browse to work with a shared browser tab or hand a login
  back to the user through the Browse MCP. Skip headless test runs.
---

# Browse

Prefer the configured Browse MCP. Follow its live tool descriptions.
In the default mode, use `status` and `tabs` directly and call `handoff()`
inside `execute` for private steps.

A connected browser with no listed tabs is ready. Ask the user to share
an existing tab if needed. If the browser is offline, report the
blocked step. Keep the existing pairing.

For CLI diagnostics, use `browse status` only with the same executable
and relay settings as the configured MCP. If the target is unclear,
report the missing configuration instead of starting another relay.
