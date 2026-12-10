# Connection

Check the installed CLI with `browser-harness --version`. When mise manages
the tool, use `mise exec -- browser-harness` if the CLI is missing from PATH.
For installation, see the [Browser Harness package](https://pypi.org/project/browser-harness/).

## Connection failures

- If a startup command succeeds but the daemon is absent on the next call,
  check `BH_HOME`, `BH_RUNTIME_DIR`, and `BU_NAME` on both calls. If they match,
  the launch context may have terminated the daemon when the command exited.
  Use an available host execution context that keeps the daemon alive or
  report the blocker.
- If Chrome requests remote debugging permission, keep the original command
  running and wait for the user to click **Allow**. If debugging is disabled,
  direct the user to `chrome://inspect/#remote-debugging`. Repeated attach
  attempts may produce additional prompts.
- `BH_CHROME_PATH` can select the Chrome or Chromium executable used at launch.
  When the task specifies a local DevTools endpoint, set `BU_CDP_URL` for HTTP
  or `BU_CDP_WS` for WebSocket before starting the daemon. Pass the complete URL
  with any access query parameters. Choose a fresh daemon name if another daemon
  already serves a different endpoint.
- If a daemon dedicated to the task stays unresponsive, run
  `browser-harness --reload` with the original daemon name, then reconnect.
  Restart a shared daemon only when its other users can reconnect safely.
  The CLI manages its runtime socket and PID files.
- If the attachment reports an internal page or the omnibox, use the
  [tab workflow](tabs.md) to select the intended target.
