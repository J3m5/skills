# Connection

Check the installed CLI with `browser-harness --version`. When mise manages
the tool, use `mise exec -- browser-harness` if the CLI is missing from PATH.
For installation, see the [Browser Harness package](https://pypi.org/project/browser-harness/).

## Connection failures

- If a startup command succeeds but the daemon is absent on the next call,
  compare `BU_NAME`, `BH_HOME`, and `BH_RUNTIME_DIR` across the calls. If the
  settings match and the launcher exited, retry with a persistent sandboxed
  launcher. If the sandbox still prevents startup or reachability, request
  approval to run just the startup command outside the sandbox. Repeat `doctor`
  from the default sandbox before sending browser code.
- When inspecting daemon startup, check whether `bu-<name>.log` exists in
  `BH_TMP_DIR` or, by default, the `tmp` directory under the Browser Harness home.
  On Linux the home is `BH_HOME` (or `BROWSER_HARNESS_HOME`) when set, then
  `$XDG_CONFIG_HOME/browser-harness`, then `~/.config/browser-harness`.
- If Chrome requests remote debugging permission, keep the original command
  running and wait for the user to click **Allow**. If debugging is disabled,
  direct the user to `chrome://inspect/#remote-debugging`. Repeated attach
  attempts may produce additional prompts.
- `BH_CHROME_PATH` can select the Chrome or Chromium executable used at launch.
  When the task specifies a local DevTools endpoint, set `BU_CDP_URL` for HTTP
  or `BU_CDP_WS` for WebSocket before the first health check. Pass the complete
  URL with any access query parameters. Choose a fresh daemon name if another
  daemon already serves a different endpoint.
- If a daemon dedicated to the task stays unresponsive, run
  `browser-harness --reload` with the original daemon name, then reconnect.
  Restart a shared daemon only when its other users can reconnect safely.
  The CLI manages its runtime socket and PID files.
- If the attachment reports an internal page or the omnibox, use the
  [tab workflow](tabs.md) to select the intended target.
