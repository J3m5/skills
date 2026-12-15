# Connection

Check the installed CLI with `browser-harness --version`. When mise manages
the tool, use `mise exec -- browser-harness` if the CLI is missing from PATH.
For installation, see the [Browser Harness package](https://pypi.org/project/browser-harness/).

## Select the local session

Use the shared local daemon (`BU_NAME=default`) unless the task specifies
another. Keep the same runtime directory, daemon and endpoint across calls.
For parallel jobs in one thread, assign distinct `BH_OWNER` values before
the first call. Ownership separates tabs within the same browser profile.

Check the selected daemon from the environment that will run browser code.
The strict probe returns status 1 when unhealthy. Inspect its JSON even then.

```bash
BH_REQUIRE_EXISTING_DAEMON=1 browser-harness doctor --json --require-existing-daemon
```

- **Ready**. Require `healthy: true`, the intended `daemon.name` and
  `daemon.browser_ready: true`. Reuse it.
- **Alive but disconnected**. If `daemon.alive` is true and
  `daemon.browser_ready` is false, check whether Chromium is awaiting
  user approval. Recheck after approval. Keep the existing launcher open
  and avoid starting a second daemon or restarting a shared one.
- **Absent**. If `daemon.alive` is false, check the selected environment
  and any pending startup before starting the local daemon once. Missing
  or malformed output alone does not establish absence.

## Keep a sandboxed launcher alive

When the sandbox ends background processes at command exit, use a persistent
terminal (`tty: true` and a short yield in Codex) for the launcher.

```bash
BU_AUTOSPAWN= BH_NAMED_LOCAL_DAEMON=1 BH_REQUIRE_EXISTING_DAEMON=0 \
  browser-harness <<< 'print("Browser Harness connected")' &&
  read -r bh_startup_done
```

After the ready message, repeat the strict probe from a separate call in
the same environment. Keep the launcher open during the task and send a
newline after the final call. For browser operations, require the existing
daemon to avoid silently starting a different session.

```bash
BH_REQUIRE_EXISTING_DAEMON=1 browser-harness < script.py
```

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
  or `BU_CDP_WS` for WebSocket before the first health check. Keep private endpoint details
  out of output. Do not reuse a daemon bound to another endpoint.
- If a daemon dedicated to the task stays unresponsive, run
  `browser-harness --reload` with the original daemon name, then reconnect.
  Restart a shared daemon only when its other users can reconnect safely.
  The CLI manages its runtime socket and PID files.
- If the attachment reports an internal page or the omnibox, use the
  [tab workflow](tabs.md) to select the intended target.
