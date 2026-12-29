---
name: herdr-core
description: Run, inspect or control persistent Herdr Core terminals with hc, follow remote jobs read-only, handle sudo boundaries, or diagnose a Codex session inside Herdr. Skip ordinary one-shot shell commands.
---

# Herdr Core

Read `hc --skill` on the controlling host. Check `hc --version` and the
target in `hc machine ls` before remote work. Reuse an existing connection.
For a non-sensitive job, check the terminal with `hc get <address> --json`. A name can be
reused. Confirm the machine, program and ID before sending input.

## Sudo and private input

For sudo, consult `auth:interactive-authentication` when available. Keep
the host review for the exact operation. Use Herdr for an authorized job
only if the target and review are preserved. Prefer direct execution for
one-shot requests. On Linux check NoNewPrivs in the actual target context
after review. If still set, stop. Never use Core, another terminal or a
different launcher to bypass a restriction.

A refusal or cancellation ends the attempt. If a separate operator action
is authorized, let the operator start it in their own trusted terminal.
Keep their private terminal off limits, including after authentication.
Never prefill commands, send input, attach or read it. Verify the effect
separately.

## Observe

Only observe identified jobs with non-sensitive output. Use
`hc read <address> --lines 0` for the visible screen. History reads can
scroll an interactive program. Use `hc attach --observe --history 100 <address>`
in a separate terminal only when the history is also safe. Otherwise keep to
snapshots or an existing read-only viewer. Never fall back to a writable
attachment. Observation protects that viewer's input and size only.
Keep secrets out of transcripts. Closing the observer leaves the job alive.

## Control an authorized task

- Use the project's mise task when available. Check for an existing run
  first. For an independent job, run
  `hc run --bg --no-parent --on <machine> --name <name> -- <program> <args>`.
  Keep the returned machine-qualified ID. Keep default parent ownership
  for work that should end with its caller.
- Read status before sending input. Use `hc send --if idle` for a reporting
  agent. A silent program has no reported state. Never override a blocked
  prompt or type into an observer on a status mismatch.
- Use `hc wait <address>` and inspect the reason, state and exit code.
  An idle agent, timeout or disconnected client does not prove completion.
  Preserve the output and result before removing a finished test terminal.
  Avoid `--rm` for short jobs because Core 0.1.23 can lose their exit code.
- For a requested Codex launch inside Core, verify support for
  `codex --no-daemon` to keep commands in the terminal context. Respect
  the host's delegation rules. A terminal grants no extra authorization.
  Never restart a shared core to fix a single job. Isolate tests with a
  separate `HC_SESSION` and temporary XDG directories.

For window layout only, consult `herdr-app --skill` on the desktop host.
