# Hook feedback and revision validation

## Keep the commit path fast

Run `hk builtins` first. Confirm the selected Pkl package provides
`Builtins.arbitre`. With hk 2.18.0 and the installed schema, use
`import "hk:/Builtins.pkl"` and add this entry to the hook's steps.

```pkl
["workflows"] = Builtins.arbitre
```

The builtin covers workflows, composite actions and Dependabot, with
SARIF, `check_diff` and a fix command. Preserve local exclusions and
check the [hook's fix policy](../../hk/references/hooks-and-staging.md#which-content-was-checked)
before enabling it. Retain full lint for cross-file effects and config
changes. Check lockfile coverage separately.

If the loaded schema lacks the builtin, this fallback covers workflows
only. Extend the file selection where needed.

```pkl
["workflows"] {
  glob = List(".github/workflows/*.yml", ".github/workflows/*.yaml")
  batch = true
  diagnostic_format = "sarif"
  check = "arbitre --format sarif -- {{files}}"
}
```

With hk 2.17.0 or 2.18.0, use `hk validate --json` then
`hk run pre-commit --plan --why workflows --json`. Match the installed
hook's environment. Keep debug and verbose logs out of the SARIF stream.
Check rule ID, location and actual tool status. A PATH shim can resolve
while its backing executable is unavailable. Verify `mise which arbitre`
and `mise which shellcheck` when mise owns both.

For partial commits, use the project's index-preserving hook strategy.
In a disposable repository with Git stashing, stage an invalid expression,
repair only the working file and run `git hook run pre-commit` with the
installed launcher. Expect rejection and preservation of both versions.
Check the failing rule, since a stash setup failure can also reject a commit.
Stage the repair and retry. Keep fixes explicit unless automatic staging is
part of project policy. For reviewed patch integration inspect
`hk util sarif-diff --help` and the [official hk recipe](https://arbitre.jdx.dev/hooks).

## Reuse a local result only for the work it covers

Some mise projects provide `ci:plan`, `ci:sandbox`, `ci:local` and `ci:test`.
Inspect their definitions and `--help`. These names are project conventions.
A plan may accept several events while the executable task covers only push.

- Resolve every outgoing Git ref from [pre-push input](../../hk/references/hooks-and-staging.md#validate-outgoing-commits).
  Skip deletions and deduplicate commits only for identical event inputs
  and checks. Git can export the original repository's paths to nested
  commands. Clear repository-local
  Git variables for independent checkouts, preserving the original index
  for staged checks.
- For trusted tasks, try [mise run --at](../../mise/references/tasks.md#check-a-git-revision)
  before managing worktrees manually. Verify preparation, cleanup and
  reporting after failure. Where a clean disposable clone is needed for
  isolation, retain it. Verify HEAD and tracked inputs before the run.
  Limit parent config discovery with MISE_CEILING_PATHS. Give the runner a
  private home, narrow environment and dedicated writable stores. Keep
  validation records outside job-writable paths. Avoid caching secret scans.
- Invalidate previous success before running. Require a fresh final-step
  revision marker and a new parsed report with the required successful
  checks. Validate the report against the expected schema and coverage.
  Job-generated markers are evidence for trusted workflows only.
- Bind any reusable success to revision, event, check set, platform, actual
  tool versions, configs, lockfiles, scripts, executable bits and relevant
  environment inputs. Recheck inputs before atomic publication. Expire old
  records. On missing, malformed, busy or stale evidence run the full check.
- Compare a forced check, local CI and reuse with different destination refs
  on a disposable bare remote. A push to an unchanged ref may skip the hook.
  Test invalidation after changing an input and after a failed run. Use
  CI_REUSE=0 only if the repository implements it.

## Reproduce the skipped-job trap

In an empty temporary Git repository, save this as .github/workflows/ci.yml.
Commit it locally with a synthetic identity. No external actions are needed.

```yaml
name: Check
on: [push, pull_request]
permissions: {}
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
jobs:
  verify:
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    timeout-minutes: 2
    steps:
      - run: echo CI_PROBE_DONE
```

After reviewing the fixture, run the sandbox check and stop on failure.
Then run these commands individually and capture their statuses.

```sh
arbitre run --list --json --event pull_request ci
arbitre run --dry-run --event pull_request ci
arbitre run --sandbox on --net=none --cache=off --event pull_request ci
arbitre run --sandbox on --net=none --cache=off --event push ci
```

On runner behavior 1 the list can report selected true while the pull request
run skips verify and exits zero. Push must execute the step and report success.
Replace the echo with `exit 7` in the fixture and repeat push. Expect job
failure and a nonzero runner status. Never treat a printed command containing
the marker as proof that the step completed.
