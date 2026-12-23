# Lint, repair and update

## Establish coverage

From the repository root, `arbitre` discovers workflows, eligible composite
actions, Dependabot config and the Actions lock file. Explicit files restrict
coverage. After a focused check, scan the repository when shared config,
local actions or reusable workflows changed. A line filter such as
`--changed-since REV` can hide findings elsewhere. For editor input use
`arbitre --stdin-filename .github/workflows/ci.yml -` with stdin as the
only operand.

Inspect .github/arbitre.yaml or .yml, inherited config, user overrides,
the profile, rule levels, ignores and baseline. Check whether online checks
are enabled before invoking the tool with private references. Inspect
`arbitre --list-rules` and `arbitre --explain RULE`. The latter explains
lint rules. Runner refusals use a different command.

For machine consumption capture the command's own status and keep stderr
separate. Check the JSON array or SARIF results for rule, file and location.
Missing ShellCheck or Pyflakes can reduce coverage while lint exits zero.
Verify executable resolution and external tool status even when a shim exists.

| Lint status | Interpretation                                                             |
| ----------- | -------------------------------------------------------------------------- |
| 0           | No counting finding after filters, or a successful informational operation |
| 1           | Counting findings remain, or a preview would change files                  |
| 2           | Invalid CLI arguments or incompatible options                              |
| 3           | Operational failure such as unreadable input or invalid config             |

Warnings and informational findings normally do not fail lint. Preserve
the repository's severity policy and check whether it uses `--strict-exit`.
A report command or baseline write can also succeed without checking a gate.

## Fix a finding

1. Reproduce the original scope. Preview `arbitre --diff -- FILE` and
   inspect `--show-fix-status` for unresolved findings. Use `--fix-rules`
   to constrain the edits when needed.
2. If editing is requested, preserve local changes and apply only reviewed
   fixes with `arbitre --fix -- FILE`. Review the diff, rerun lint and test
   the affected behavior. Avoid enabling unsafe fixes to clear a report.
3. For template injection, pass untrusted event text through an environment
   variable and quote the shell expansion. Check downstream argument
   handling too. Avoid suppressing a real issue with an ignore or baseline.

For existing debt, compare a normal scan with `--no-baseline`. Use
`--baseline-check` on an existing baseline to find stale entries. Review
new findings before any `--baseline-write`, which can absorb them and exit
successfully. Keep a reason and expiry for narrow exceptions.

## Updates and v3 migration

Lint findings and action freshness are separate. On Arbitre 3.1.0,
`arbitre update --check` queries GitHub. Exit 1 can mean an available
update, a policy violation or an unverifiable reference. Add `--freeze`
for a SHA pinning policy. Preserve minimum release age. Preview changes
with `arbitre update --diff` and reserve `--apply` for requested edits.

Identify one updater per file. If Arbitre owns workflows, check whether
Taze also scans them. With Taze 21.3.0 use `--no-github-actions` to
exclude them and `--include-locked` to check exact npm versions. Verify
with a known outdated pin before accepting a clean report.
An existing .github/workflows/actions.lock can trigger a relock through
`gh actions-lock` even if references did not move. Review both diffs.

For jactionlint v2, inventory the CLI, tool backend, lockfiles, hooks, action
references, schema URLs, environment variables, output templates and fixtures.
In v3 the old config filenames and ignore comments have compatibility
warnings. Rename the baseline explicitly. Verify each consumer of structured
output after migration. Keep the old comparison results until parity is clear.

See [CLI and status](https://arbitre.jdx.dev/cli),
[configuration](https://arbitre.jdx.dev/config), [fixes](https://arbitre.jdx.dev/fix),
[baselines](https://arbitre.jdx.dev/baseline), [updates](https://arbitre.jdx.dev/update)
and [v3 migration](https://arbitre.jdx.dev/v3-migration).
