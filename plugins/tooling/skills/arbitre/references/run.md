# Rehearse a workflow locally

## Select and inspect

Run from the intended checkout. Substitute the actual workflow stem, event
and job. Review the dependency graph before choosing a subset.

```sh
arbitre run --list --json --event pull_request ci
arbitre run --dry-run --event pull_request ci
arbitre run --check-sandbox
```

`--job JOB` includes dependencies. Inspect stages, required matrix cells,
conditions and runner labels. A matrix from upstream outputs may only be
known at runtime. A selected job can still be skipped by its condition.
A dry run shows expanded steps without executing them. Keep rendered values
private. Use a sanitized `--event-file` for missing payload fields and
`--input NAME=VALUE` for dispatch inputs. Never assume a simulated event
proves that GitHub would trigger the workflow.

Try the existing hosted workflow first. Expand called scripts and compare
the required checks, artifacts and event conditions. Document local setup
differences. Inject a defect in a required check and then make the job
skip in a fixture. Both must block acceptance. See the
[skipped-job example](integration.md#reproduce-the-skipped-job-trap).

## Check the execution boundary

- Inspect scripts, actions, reusable workflows and container requirements.
  Repository actions and external reusable workflows normally require full
  commit pins. Keep image digests and sandbox protections. Resolve a refusal
  with `arbitre run --explain ID` or `arbitre run --explain list`.
- Run the sandbox probe in the same environment as the job launcher.
  On Linux, check both workspace writes and denial of a private home file.
  A temporary HOME under shared /tmp failed the denial test on Landlock
  ABI 8. Moving the private home outside shared paths passed. Review PATH,
  allowed directories, mounted sockets and platform warnings. A successful
  probe covers only the tested operations.
- Network access defaults to open. Use `--net=none` for self-contained steps.
  It also prevents access to the local Actions cache service. Unix sockets
  may still work. For required downloads, assess `--net=proxy` with explicit
  `--allow-net` hosts. Learning mode permits traffic. Keep secrets out of
  probes. Review runner downloads and container engine access separately.
- The default copy can include dirty edits, untracked non-ignored files
  and Git metadata. For [push evidence](integration.md#reuse-a-local-result-only-for-the-work-it-covers),
  prepare the exact commit first. Arbitre 3.1.0 has no `run --ref`.
  Run from that checkout and reserve `--in-place` for disposable trees
  with no concurrent writers. Clean up caller-created worktrees on failure.
  A different checkout ref can cause runner downloads even when step
  networking is disabled.

## Execute and interpret

For a reviewed, self-contained push workflow, a restricted trial is:

```sh
arbitre run --sandbox on --net=none --cache=off --timings --event push ci
```

Record the exit code and compare the final summary with the required jobs
and cells. An all-skipped run can return zero. Inspect conditional steps,
post steps, allowed failures and cancellations before declaring coverage.
Capture actual assertions or fresh reports from required steps.

The local checkout replacement can reuse the workspace. A different
repository, ref or path may require the real checkout action. Upload and
download replacements use local artifacts under .arbitre/artifacts.
Inspect artifact contracts explicitly. Permissions, OIDC, protected
environments, concurrency policy and other operating systems may still
require hosted checks. Never extend a local pass to those guarantees.

## Separate trigger policy from local simulation

Removing a push-only job condition can expose `duplicate-triggers` when
the workflow subscribes to both unrestricted pushes and pull requests.
Compare the original and proposed findings. Check documented branch policy
before limiting push coverage. If both events must remain unrestricted,
report the trade-off and keep the lint failure visible. Do not silently
suppress the rule, narrow triggers or invent conditions just to pass lint.

The local workspace can make a repository script available even when a
hosted job lacks checkout. Flag this separately. If the task is local only,
avoid changing token permissions or introducing remote actions to reproduce
the problem. When hosted execution is in scope, verify the project's pinning
and permission policy before adding checkout. Exercise the real check's
failure path in a disposable copy if its only signal is a success message.

## Diagnose repeated runs

Distinguish downloaded action sources, tool stores, the local Actions cache
and a project's validation record. Inspect `arbitre cache path` and
`arbitre cache ls` before changing anything. Use `--cache=read-only` for
a restore without saving and `--cache=off` to test without the Actions cache.
Neither clears tool stores. Compare timings on the same revision and event.
Avoid deleting unrelated keys. Cache restoration alone cannot prove test execution.

See the [runner guide](https://arbitre.jdx.dev/run) and
[versioned runner documentation](https://github.com/jdx/arbitre/blob/v3.0.0/docs/run.md).
