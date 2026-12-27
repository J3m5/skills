# Connection

Check `browser-use --version` and `browser-harness --version`. The first
reports the bundled harness version. Keep the separate harness CLI for
the strict JSON probe. If mise manages the tools, use `mise exec --` before
a missing command. See [Browser Use](https://pypi.org/project/browser-use/) and
[Browser Harness](https://pypi.org/project/browser-harness/).

## Select the local session

Use `BU_NAME=default` for desktop Chromium. For a provisioned headless
browser, use the daemon name from the host instructions on every call.
Keep the same runtime directory, daemon and endpoint across calls.
For parallel jobs, assign each task a distinct `BH_OWNER` before its
first call. Ownership separates tabs within the same browser profile.

Set `ANONYMIZED_TELEMETRY=false`, `BH_TELEMETRY=0` and `BH_RECORD=0`.
Leave `BU_AUTOSPAWN` unset or empty to prevent cloud startup. Check
`browser-use telemetry status` if unsure. Local DevTools access does
not require a Browser Use Cloud account.

## Check access before diagnosing an outage

For a read-only browser task, limit the actions to observation. Keep the
host's configured profile when testing a normal session. Forcing Codex
`-s read-only` changes socket access on Linux. Respect any required sandbox.

When `CODEX_SANDBOX_NETWORK_DISABLED=1` or socket access is uncertain,
check the selected socket first. Also use this check if the strict probe
unexpectedly reports `alive: false`. Browser Harness 0.1.16 can return that
result for a permission error. Use the same `BU_NAME` as the strict probe.

```bash
BU_NAME=default python3 - <<'PYTHON'
import os
import socket
from pathlib import Path

env = os.environ
config = Path(env.get("XDG_CONFIG_HOME") or Path.home() / ".config")
home = Path(env.get("BH_HOME") or env.get("BROWSER_HARNESS_HOME") or config / "browser-harness")
runtime = Path(env.get("BH_RUNTIME_DIR") or home / "runtime").expanduser()
path = runtime / f"bu-{env['BU_NAME']}.sock"
try:
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(1)
        client.connect(str(path))
except OSError as error:
    raise SystemExit(f"Socket check failed: {error}") from None
print("Socket reachable")
PYTHON
```

- **Permission denied** (`EPERM` or `EACCES`). Report blocked access. Do
  not retry unchanged, start another daemon, change permissions or switch
  profiles. If access is approved later, repeat the strict check.
- **Missing or refused** (`ENOENT` or `ECONNREFUSED`). Check the name and
  runtime directory. A stale socket can remain after a reboot. Follow the
  strict check below before recovery. Never delete a shared socket.
- **Timeout or other error**. Report the connection error. Daemon state
  remains unknown.

## Verify the daemon and browser

A reachable socket alone does not establish browser readiness.
Check the selected daemon from the environment that will run browser code.
The strict probe returns status 1 when unhealthy. Inspect its JSON even then.

```bash
BU_NAME=default browser-harness doctor --json --require-existing-daemon
```

- **Ready**. Require `healthy: true`, the intended `daemon.name` and
  `daemon.browser_ready: true`. Verify the expected browser with
  `list_browsers()` before acting. Stop on a mismatched target.
- **Alive but disconnected**. If `daemon.alive` is true and
  `daemon.browser_ready` is false, check whether Chromium is awaiting
  user approval. Recheck after approval. Keep the existing launcher open
  and avoid starting a second daemon or restarting a shared one.
- **Unreachable**. If `daemon.alive` is false, rule out blocked access,
  a mismatched runtime and pending startup. Only start a desktop daemon
  once absence is confirmed and startup is allowed. For a managed headless
  daemon, report the outage and follow its recovery procedure.

## Run browser code

For desktop Chromium, inspect the target and list tabs before choosing one.
For a named session, replace `default` in both the probe and execution commands.

```bash
BU_NAME=default BH_REQUIRE_EXISTING_DAEMON=1 browser-use <<'PYTHON'
print([(b["name"], b["kind"]) for b in list_browsers()])
print(len(list_tabs(include_chrome=False)))
PYTHON
```

Keep the strict flag on every script. If the daemon disappears after the
probe, repeat the check and recover the same session.

## Start an absent desktop daemon

When the sandbox ends background processes at command exit, use a persistent
terminal (`tty: true` and a short yield in Codex) for the launcher.

```bash
BU_NAME=default BU_AUTOSPAWN= BH_NAMED_LOCAL_DAEMON=1 BH_REQUIRE_EXISTING_DAEMON=0 \
  browser-harness <<< 'print("Browser Harness connected")' &&
  read -r bh_startup_done
```

After the ready message, repeat the strict probe from a separate call in
the same environment. Keep the launcher open during the task and send a
newline after the final call. For browser operations, require the existing
daemon to avoid silently starting a different session.

```bash
BU_NAME=default BH_REQUIRE_EXISTING_DAEMON=1 browser-use < script.py
```

## Connection failures

- If a startup command succeeds but the daemon is absent on the next call,
  compare `BU_NAME`, `BH_HOME`, and `BH_RUNTIME_DIR` across the calls. If the
  settings match and the launcher exited, retry with a persistent sandboxed
  launcher. If the sandbox blocks the socket, stop and report the restriction.
  Starting another process outside the sandbox cannot grant the client access.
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
