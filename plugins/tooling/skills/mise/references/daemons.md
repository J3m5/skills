# Daemon lifecycle and ownership

Start dependencies and verify readiness before launching consumers. Stop
consumers and other writers before their storage service. Check that the
peer worktree stays healthy. For frontend HMR, test a source edit separately
from a dependency built into `dist`. Inspect the package exports and rebuild
or restart the relevant watcher if the application consumes generated files.

For periodic runs on Linux, first check [systemd timers](systemd.md).

## Establish the service and its owner

Check the effective project config and profile, mise's version, and pitchfork's
version when available. Daemons need `experimental = true`, trusted project
config, safe mode off, and pitchfork 2.25.0 or newer. Proxy,
task-backed daemons, templated commands and Windows features have higher minimum
versions. Use the upstream requirements matrix for the requested feature.
Start/restart/register and daemon-dependent tasks can install missing tools,
including pitchfork. Inspection with `mise daemons ls --json` does not register
daemons or start a supervisor.

Identify whether the daemon is a custom command, container image, preset, mise
task, project reference or shared provider before changing it. Edit the owning `[daemons]`
declaration, not the generated pitchfork config. A higher-precedence declaration
replaces the entire daemon rather than merging its keys.

## Start and diagnose the intended processes

Inspect `mise daemons ls --json`, `mise daemons status <name>`, and the relevant
logs. `logs` needs a running supervisor. Its absence is distinct from an
application error. Check command/tool resolution, the owner's environment,
readiness checks, dependencies and ports before reinstalling or restarting.

Start a named daemon with `mise daemons start <name>` and confirm it becomes
ready. Starting also starts its dependencies. Without names, start uses the
`default` group if declared, otherwise every project daemon. Stop without names
stops every registered project daemon. Use the intended names or groups.

A task's `daemons` can leave services running after it exits. For a service
backed by a task, declare service dependencies on the daemon. The task's
own daemon requirements are skipped to avoid recursion. For a shell wrapper,
`exec` lets the managed process receive stop signals.

## Readiness is distinct from health

A successful `ready_port` proves a socket accepts connections. Choose an
application request when the service must already answer queries. Multiple
readiness checks are alternatives. The first success permits dependent work.
Combine requirements in one `ready_cmd` when all must hold.
An unbounded check can keep startup waiting after other checks expire.
`ready_delay` applies only without another check. A `oneshot` daemon
waits for successful completion and cannot use readiness or health probes.

Ongoing health probes can begin during startup. Every configured kind
must pass for a healthy cycle. Allow for slow initialization when choosing
intervals, timeouts and the failure budget. Probe `retries` counts failures
until termination. Daemon `retry` controls restarts, so a failed health
check can leave a service stopped. `mise doctor project` only runs explicit
project diagnostics once.

## Worktrees and sharing

Inspect resolved IDs, ports and URLs with `mise daemons ls --json` and
`mise daemons urls --json`. Preserve per-worktree namespaces and data isolation.
A custom/task automatic port needs `{ auto = true, base = ... }`. `"auto"`
alone is for presets. Fixed ports must be free. Disabling namespace suffixes
shares IDs and can cause collisions. Literal qualified dependencies do not
follow a worktree suffix.

A `project` reference uses the other project's tools, environment and data.
Trust is not granted automatically and preset connection variables are not
exported into the referring project. A global shared provider shares the server,
with separate checkout databases/accounts, and has different lifecycle and data
ownership. Shared providers are unsupported on Windows.

Read named ports through `<DAEMON>_<NAME>_PORT`. A custom service needs
a base per automatic port. With container daemons, distinguish published
host ports from internal ports and persistent volumes from container state.

## Persistent data and cleanup

Stopping a daemon does not reset its data. Locate `data_dir` and `state_dir`
from `mise daemons ls --json`. Changing `data_dir` does not move existing data.
Stop before copying or migrating it, and preserve data across major database
upgrades using the database's migration tools. Two live instances must not use
one data directory. Removing a worktree can delete data stored inside it.

For requested cleanup of deleted projects, preview `mise daemons prune --dry-run`.
Pruning stops/unregisters affected daemons and deletes their managed state and
default data, not just cache. A provider's data belongs to all its consumers.
Resetting one checkout's database must not delete the provider's data directory.

See [the daemon guide](https://mise.jdx.dev/daemons.html) for feature
requirements and platform support.
