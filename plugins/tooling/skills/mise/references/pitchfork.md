# Pitchfork at the mise boundary

Use the official `pitchfork` skill for the standalone CLI and pitchfork.toml.
For mise declarations see [daemon ownership and lifecycle](daemons.md).
The examples below target Pitchfork 2.39.0 with mise 2026.12.10.

## Distinguish declaration, registration and running state

Check the active profile in the intended checkout. For a service called web
in a dev profile, inspect `mise -E dev daemons ls --json` first. Compare with
`mise -E dev exec -- pitchfork config list --json`. A registry can include
other projects, omit an unregistered service or keep a stopped project.
Match the directory and namespace before reading status. Edit the declaring
profile and keep the same profile when starting, diagnosing and stopping.
Keep generated files under mise's state directory untouched.

## Decide whether to restart

For a standalone service use `pitchfork start web --if-changed`. For a
mise-managed service, verify flag forwarding with the installed help. With
the versions above, a named service accepts the following sequence.

```sh
mise -E dev daemons start web --if-changed
mise -E dev daemons status web --json
```

In a disposable copy repeat the sequence without edits, then after a harmless
change to the run command. Verify a stable PID first, then a replacement PID
and a successful application probe. With watch patterns a previous ordinary
start can require one restart to establish the file baseline. The comparison
covers the definition and watched content. For inherited environment changes
or credential rotation, explicitly restart affected consumers and check that
they picked up the new state without printing secrets. A running dependency
may have its own lifecycle. For HMR, verify the live client update separately
and avoid watching the same source files at both layers.

## Test two checkouts

Mise can already distinguish linked checkouts. Compare resolved IDs before
adding overrides. When a standalone Pitchfork project has linked worktrees
with identical directory names under distinct parents, test this top-level
rule in pitchfork.toml before any daemon table.

```toml
worktree_namespace = "{{ worktree.name }}-{{ worktree.parent }}"
```

Choose a distinguishing component that is unique across your actual paths.
Check `pitchfork status web --json` from both checkouts. Confirm different
IDs, processes, loopback ports and storage roots for independent instances.
Stop one named service and probe its peer. For persistent data, stop writers,
snapshot the volume and replay journals together, restore offline and replay
a synthetic operation. Check both balance and event count. Isolate browser
profiles separately because cookies can cross ports on the same host.

See [conditional start](https://github.com/jdx/pitchfork/pull/1231) and
[worktree namespaces](https://github.com/jdx/pitchfork/pull/1219).
