# Task selection and execution

## Definitions

`mise tasks ls --extended` and `mise tasks info <task>` distinguish TOML,
executable file tasks and inherited definitions. Global file tasks can still
come from `MISE_GLOBAL_CONFIG_ROOT` when `MISE_CONFIG_DIR` changes. In tests
isolate the home directory too. `mise tasks validate --json <task>` checks
definitions, dependency cycles and scripts. Warnings can coexist with exit 0.
Removing a file task through `tasks rm` can delete its script.

## Arguments and reusable definitions

Use `usage` on TOML tasks or `#USAGE` on file tasks when arguments need names,
choices, validation or help. Resolved values reach scripts as `usage_*` variables
and templates as `usage.NAME`. Quote shell expansions. Without a spec, extra
arguments are forwarded. For a wrapper that owns its argument parser, use the
task's `raw_args = true` or a one-off `--` separator. Mise flags still belong
before the task name.

Use `[task_templates.NAME]` and `extends` for shared definitions. A template is
not a runnable task or a Tera expression. Keep team templates in the repository,
not only in personal global config. Tools/env/vars merge by key, while dependency
lists are replaced when non-empty. An empty `depends = []` inherits the template's
dependencies rather than clearing them. Inspect `mise tasks info <task>` after
merging. Templates cannot extend templates or grant task secrets.

## Selection

Quote task patterns to avoid shell
expansion. `*` stays within one colon group, `**` crosses groups. Repeated
`--tag` filters select **any** matching tag. A name pattern narrows the set.
Dependencies still run regardless of tags. A listing with `--no-global`
does not constrain a subsequent run.

In monorepos, `//path:task` resolves from the monorepo root and `:task`
from the nearest config root. `mise tasks graph --explain` exposes the
workspace graph. Preview changes with `mise run --affected --affected-json <task>`.
The default can include unstaged, staged and untracked changes in addition to
commits. Use `--affected-committed` for a committed range only.
Outside monorepos, selection includes changes to task definitions and
scripts. Tasks without static sources may match any change.

## Ordering and failure

`depends` schedules work. `wait_for` orders tasks already selected.
`depends_post` can clean up after a started task fails. It cannot run for
a task blocked by an earlier prerequisite. `--continue-on-error` can
schedule dependents even after their prerequisites fail.

`--skip-deps` skips task dependencies and daemon startup. `--no-deps`
skips package providers. `skip_if` runs after prerequisites. Exit zero
means a successful skip, ordinary nonzero means execute. Startup errors
and timeouts fail the run. Use the body for mandatory failing checks.

A task lock (`lock = true`) serializes the task across repository worktrees.
Named locks share capacity across projects. Locks are taken after dependency
and freshness checks. `--lock-timeout` bounds lock waiting separately from
the task timeout. Pools can request several slots atomically.

## Repeat runs

`mise watch --once` waits for a matching change before executing. Without
sources it watches the current directory. For long-running dependencies
see [daemons](daemons.md). A comparison with `mise run --at REV` executes
the revision's config in a temporary worktree, without ignored dependencies.
External services remain shared. Check the project's worktree conventions.

See [run options](https://mise.jdx.dev/cli/run.html) and
[task configuration](https://mise.jdx.dev/tasks/task-configuration.html).
