# Freshness and artifact restoration

## Workspace installation inputs

Compare pnpm workspace globs with mise dependency sources, tracked member
manifests, lockfile importers and the outgoing commit. Include the workspace
file for catalog changes, including named catalogs. Check exclusions and
verify that a new member, a manifest edit and a catalog-only edit each
invalidate a warm installation. Use a disposable copy. Verify a missing
executable is detected even with intact install markers.

Before copying a package store or its internal database, check the selected
manager's help. With pnpm 12.30.1, `--frozen-store` opens the store read-only,
`--frozen-lockfile` protects the lockfile and `--offline` requires packages
to be available locally. Check a cold miss and policy validation in the
destination worktree. Preserve trust checks when paths change.

## What invalidates a task?

Ordinary freshness compares sources, their recorded file list, timestamps
and sizes, including the defining config and file-task script. Missing
outputs or added and deleted sources can invalidate a result.
Automatic outputs use a success marker. An explicit `outputs = []` disables
ordinary skipping but can still allow artifact restoration.

A dependency with `sources` normally invalidates its dependents when it
runs or restores artifacts. Since 2026.12.6 this includes separate invocations.
With `[settings.task] source_freshness_hash_contents = true`, a dependent
whose sources cover **all** the dependency's output files can instead
stay fresh when those files have identical contents. For example, a generator
that discards a changed comment may leave its consumer up to date. A changed
generated value must still trigger the consumer. Content hashing alone
does not enable the artifact cache.

## Artifact eligibility

Experimental artifact caching requires `experimental = true`, task-level
`cache.enabled = true`, nonempty sources and explicit outputs. Raw and
interactive execution disable artifact reuse in 2026.12.6. A raw run can
still skip an up-to-date task. Compare [reported statuses](task-results.md)
and actual output files before diagnosing a cache miss.

Keep outputs relative to the task directory and disjoint from sources.
Include inputs such as lockfiles, `cache.env` and external state via
`cache.command_inputs`. Check whether a generated file matches a source
glob. A source change while the task runs can prevent storing its result.
External effects such as contacting a live service require real execution.

## Choose per-run controls

| Intent                                                           | Command                                    |
| ---------------------------------------------------------------- | ------------------------------------------ |
| Force real execution without reading or writing artifact entries | `mise run --force --task-cache off <task>` |
| Rebuild and refresh entries under the existing cache policy      | `mise run --force <task>`                  |
| Consume entries without publishing new ones                      | `mise run --task-cache read-only <task>`   |
| Populate entries without reading old ones                        | `mise run --task-cache write-only <task>`  |
| Avoid the configured remote cache                                | `mise run --task-cache local-only <task>`  |

`--task-cache off` alone still allows ordinary freshness skipping. `--force`
also reruns dependencies and bypasses `skip_if`. Assess those effects before using
it. The default artifact mode is `read-write`. `--no-cache` instead refreshes
remote task files and does not disable artifact caching.

## Diagnose keys and undeclared inputs

`mise run --dry-run --task-cache-explain-json <task>` emits **JSON Lines**, one
object per task with an opaque `cache_key`, not a run report. It requires
`--dry-run`. No task body runs and no artifacts are restored or stored, but
`cache.command_inputs` still execute to compute the key. Review those commands
before treating this inspection as side-effect free. Use `--task-cache-explain`
for a human-readable explanation. `--task-cache-stats` measures actual hits and
restored bytes during a run, excluding ordinary freshness skips.

`mise cache task <task> --json` inventories local entries. For targeted eviction,
`mise cache clear --task <task>` removes local entries while keeping outputs.

On Linux, `cache.audit = true` uses strace to warn about undeclared inputs
when available. Warnings do not prevent storing a successful result.

See [task caching](https://mise.jdx.dev/tasks/caching.html) and
[the change to dependency tracking](https://github.com/jdx/mise/releases/tag/v2026.12.6).
