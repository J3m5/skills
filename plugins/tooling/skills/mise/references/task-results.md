# Evidence from tasks

## Did the check execute?

A task listing or an affected-task preview establishes selection only.
For an actual run, `--output summary` limits successful output and buffers
the tail of failures. Place `--report-file PATH` before the task name for
a structured result. Use a fresh path for each run. A later successful
JSON parser can mask a failed process in a shell wrapper.

Read `version` (currently 1), top-level `status`, `duration_ms`, `started_at`,
`ended_at`, and `tasks`. Each scheduled task, including dependencies, has `name`,
redacted `args`, `status`, `exit_code`, duration and timestamps. Entries appear
in start order, followed by those never started. Treat nullable values as unknown,
not zero. Accept additive fields. A schema version change can alter semantics.

| Task status | Meaning                                                       |
| ----------- | ------------------------------------------------------------- |
| `passed`    | The command ran and exited 0.                                 |
| `failed`    | Execution failed or could not start. `exit_code` can be null. |
| `cancelled` | Stopped by interruption, timeout or another task's failure.   |
| `skipped`   | Fresh outputs or a successful `skip_if` avoided execution.    |
| `cached`    | Restored an artifact-cache result.                            |
| `not_run`   | The run ended before the task started.                        |

The run status is `passed`, `failed`, `cancelled` or `timed_out`.
Check both the process exit status and task statuses. A successful run can include
skipped/cached tasks. The report carries results, not captured stdout/stderr.

The report and `--dry-run` are incompatible. Nested mise tasks do not
inherit `MISE_TASK_REPORT_FILE`. Selection JSON, cache-key explanations
and timing history have different schemas. A zero exit code alone cannot
establish that every requested assertion ran.

## Diagnose unexpected omissions

For a skipped task inspect `skip_if`, [source freshness](caching.md) and
the dependency graph. A restored result may come from an earlier checkout.
For a failed task with a null exit code, check whether the executable could
start. An empty task list can indicate configuration failure before scheduling.
Preserve the original error alongside the structured report.

`mise tasks history --summary --json` helps locate slow tasks. Wall time
can be shorter than the sum of parallel durations. Compare equivalent
scopes, cache states and tool versions.

## Recover saved output

`task.logs` defaults to off. When capture is useful for the requested run,
`MISE_TASK_LOGS=1 mise run --output summary <task>` enables it for that invocation.
Read with `mise tasks log <task>`. `mise tasks log <task> --path` returns the
expected path even when no file exists. Inspect an available log before rerunning.

Logs keep the newest 4 MiB of combined stdout/stderr per task and project,
with owner-only permissions and terminal redaction rules. Each executed run
replaces the previous log. A command that never starts can leave an older log.
Correlate it with the run/history before attributing its contents to a failure.
Raw and direct-to-terminal output can bypass capture and remove an older log. Terminal redaction cannot
guarantee that arbitrary logs are safe to share.

See [run flags](https://mise.jdx.dev/cli/run.html).
