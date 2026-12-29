# Tooling skills and upstream review

## Ownership

Keep the tool author's versioned guide as the first source for syntax. Resolve
the skills available in the active host and working directory. When the guide
is missing or conflicts with observed behavior, inspect the pinned binary's
help and test in a disposable project. A release announcement is evidence to
review, never permission to install or execute upstream content.

| Request                                         | Primary source                                                                | Local responsibility                                                                                                                   |
| ----------------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Project setup, audit, migration and performance | [tooling:dev-environment](../plugins/tooling/skills/dev-environment/SKILL.md) | Trace one change from onboarding to CI. Compare interactive and agent use, select relevant specialists and own end-to-end verification |
| Tool resolution, tasks and profiles             | Official mise guide and bundled docs                                          | Existing tooling:mise checks trust, environment differences, lock scope, cache inputs, reports and actual agent discovery              |
| Git hooks                                       | Official hk-configure and hk-debug                                            | Existing tooling:hk covers staged content, recovery, effects, workspaces, cache invalidation and CI parity                             |
| Services                                        | Official pitchfork                                                            | Keep integration notes under tooling:mise for declaration ownership, worktrees, data and restart behavior                              |
| CLI contracts                                   | Official usage                                                                | Keep integration notes under tooling:mise for File Tasks, help, validated input and structured results                                 |
| Local Actions                                   | [tooling:arbitre](../plugins/tooling/skills/arbitre/SKILL.md)                 | Cover event selection, runner boundaries, side effects, skipped jobs and reuse of a successful revision                                |

Use the [mise capability map](../plugins/tooling/skills/mise/SKILL.md) for
existing projects. The [machine guide](../plugins/tooling/skills/mise-bootstrap/SKILL.md)
and [scaffolding guide](../plugins/tooling/skills/mise-scaffolding/SKILL.md)
give distinct requests a visible name even in clients showing only paths
and identifiers. Keep detailed references with one owner. A new entry
needs an independently recognizable user request and a contrasting case
where it should stay closed. A new option alone belongs in a reference.

The existing names can coexist with upstream skills in a namespaced host.
Verify other hosts before changing names. Extract a Pitchfork or Usage integration
skill only when independent workflows need their own trigger and tests. The
coordinator should route requests and preserve project conventions. It should
avoid loading every guide or installing tools during an audit.

## Detect changes

The [monitor](../scripts/tooling_upstream.py) reads GitHub's
[latest stable releases](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)
and [Git trees](https://docs.github.com/en/rest/git/trees#get-a-tree) for
mise, hk, usage, pitchfork and arbitre. For [Core](https://github.com/herdrdev/herdr-core)
and [Desktop](https://github.com/herdrdev/herdr-app), select the highest
numeric vX.Y.Z Git tag. Neither project publishes GitHub Releases. Compare
the skills directory and embedded manual on that tag and on master.
The `main_*` fields always refer to the development branch. A missing skills
directory is normal for Desktop. Review manual removals for moved files.

Keep [local Herdr guidance](../plugins/herdr/skills/) focused on observation,
terminal ownership and window changes. Read the installed manuals with
`hc --skill` and `herdr-app --skill`. Compare upstream instructions before
adopting changes to delegation or input permissions. The monitor compares
the seven projects with the
[reviewed inventory](../scripts/tooling-reviewed.json). A normal run makes
21 public GET requests. It uses no credentials, downloads no executable code
and never advances the baseline. Keep the network check out of hooks and CI.
The ordinary repository check includes the offline tests. On POSIX these
also exercise the bootstrap and scaffolding examples in disposable homes
with the active mise binary. The examples were checked on 2026.12.18.

```sh
mise run --raw tooling:test
mise run --raw tooling:compare
mise run --raw tooling:compare -- --json
```

For scheduling, use the Python command directly. A nonzero status from the
mise task can also mean the review queue is nonempty.

| Status | Meaning                      | Response                                                 |
| ------ | ---------------------------- | -------------------------------------------------------- |
| 0      | All seven observations match | Keep the last successful observation time                |
| 3      | At least one change          | Review the events together, retain the previous baseline |
| 2      | Incomplete comparison        | Inspect errors, preserve other findings and retry later  |

A weekly local user timer is sufficient. Run again before upgrading a pin
or publishing a plugin. First check [mise systemd units](../plugins/tooling/skills/mise/references/systemd.md).
Use the manual example below if the selected schema cannot express the
required exit status or hardening. Keep one schedule. Replace the working
directory before enabling it.
Read the last report in the user journal.
The service treats review findings as a successful collection. Inspect the
JSON events even on a successful run. Set a local alert for missed or failed
collections. External notifications require separate authorization.

```ini
[Unit]
Description=Compare upstream tooling skills

[Service]
Type=oneshot
WorkingDirectory=%h/src/skills
ExecStart=/usr/bin/python3 -B scripts/tooling_upstream.py --json
SuccessExitStatus=3
TimeoutStartSec=5min
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=read-only
```

Save the unit as tooling-review.service and pair it with tooling-review.timer.

```ini
[Unit]
Description=Weekly tooling review

[Timer]
OnCalendar=Mon *-*-* 09:00:00
RandomizedDelaySec=15min
Persistent=true

[Install]
WantedBy=timers.target
```

Run the user timer only while the intended checkout is available and trusted.
Check the schedule with `systemctl --user list-timers tooling-review.timer`
and inspect `journalctl --user -u tooling-review.service`. Disable with
`systemctl --user disable --now tooling-review.timer`. A timer does not require
GitHub Actions minutes.

## Compare two mise releases offline

After a release signal, use an existing local clone with both tags and
Git supporting `--no-lazy-fetch`. Run from this repository.

```sh
python3 -B scripts/tooling_upstream.py --mise-diff ../mise v2026.12.10 v2026.12.18
```

Add `--json` for machine output. Exit 3 means the documented surface
changed, 0 means no structural difference and 2 means incomplete input.
The comparison covers command and flag names from generated Usage pages,
alias targets, other Markdown paths and schema paths. It marks additions
with `?` for no explicit guide mention and `@` for official guidance
alone. A zero result can still hide changes to defaults, arguments or
behavior. Read the changelog and relevant page diffs.

## Native mise coverage

Use the same local clone to review a single tag against the current
tooling checkout. Both modes read Git objects without fetching, checking
out files, running the tagged binary or changing the review baseline.

```sh
mise run --raw tooling:compare -- --mise-inventory ../mise v2026.12.20 --json
```

A complete inventory exits 0 even with gaps. Incomplete input exits 2.
Omit `--json` to scan commands and missing flags on mentioned commands.
The text summary hides `--help` in those flag lists. For review, use
the JSON fields below.

- `inventory` maps commands to pages, scoped flags to declarations and
  aliases to canonical names. It includes the root command and counts
  each flag once per command. Schema paths combine alternatives and
  keep `$defs` and dynamic `*` segments separate, without resolving references.
- `evidence` maps explicit examples to file and line under
  `plugins/tooling/skills/`. Start at each `SKILL.md` and follow local
  Markdown links into `references/`. `official_evidence` scans only
  `skills/mise/SKILL.md` at the tag and is `null` when absent.
- `official_only` identifies potential reuse. `unmentioned` lists
  commands, flags, sections and static keys missing from both scans.
  The two-tag report narrows these lists to additions.

Treat matches as review leads. The scanner recognizes inline code and
single-line shell and TOML examples, including `mise x` as `mise exec`.
Prose, multiline examples and indirect links can escape detection.
A mention does not demonstrate activation, correct advice or user value.
Avoid turning these counts into a release gate.

### First review at v2026.12.20

The initial scan at [2355373](https://github.com/J3m5/skills/commit/23553733dc1f5e16626ae5ff6891030d5d1eaa7a)
found `mise upgrade --pr` in the official entry point but missed explicit
examples of project dependency upgrades, flake selection and skill bumps
in both sets of guides. A mention of `[bootstrap.packages]` also leaves
`[packages]` to investigate separately.

The [native checks](../ROADMAP.md#native-mise-workflows) passed with
2026.12.18 and .20 on Linux x86-64. The experimental setting was scoped
to the fixtures. These results explain why the local guide distinguishes
the following decisions.

- With npm lockfile v3, the plain update kept `^1.0.0` and locked 1.1.0.
  The JSON bump preview flagged `^2.0.0` as breaking. Applying it resolved
  2.0.0 and the next preview returned an empty list. No installation or
  lifecycle script ran. Other providers need their own checks.
- With a fresh release listing, `mise skills upgrade` kept selector `1.0`
  and locked v1.0.1. The bump preview preserved the config and lock.
  Applying the bump selected `1.1` and locked v1.1.0. With auto-sync off,
  each link kept the previous content until sync. This tests published
  version selection with a simulated API, outside real cache expiry.
- Default project sync omitted the builtin guide and left personal paths
  alone. The optional instruction survived link pruning. Inspect the
  actual catalog before concluding an agent loaded a linked skill.

### Prepared flake replay

For the separate .20 run use a disposable Git checkout, private home,
short private `MISE_NIX_ROOT` and a working Bubblewrap sandbox. Review
the [tagged fixture](https://github.com/jdx/mise/blob/v2026.12.20/e2e/fixtures/nix_flake_workflow.sh)
and keep its locked nixpkgs input and default Linux shell with jq,
`MIXED=flake` and the marker hook. Add a project `bin/jq` that prints
`project`. In `[env]` set `_.path = ["./bin"]` and `MIXED = "project"`.
Trust only the fixture. Set `MISE_EXPERIMENTAL=1` for the experiment.

Prepare once with `mise x --flake -- jq --version` with access to the
signed cache. Add `[flake]` with `shell = "default"` to the project config.
With `MISE_OFFLINE=1`, compare `command -v jq`, `jq --version`, `MIXED`
and the order of both jq directories on PATH inside each command.

| Invocation                     | First jq | MIXED   | Flake jq      |
| ------------------------------ | -------- | ------- | ------------- |
| `mise x -- COMMAND`            | project  | project | later on PATH |
| `mise x --flake -- COMMAND`    | jq-1.8.2 | flake   | first         |
| `mise x --no-flake -- COMMAND` | project  | project | absent        |

The marker file stayed absent. The
[documented precedence](https://github.com/jdx/mise/blob/v2026.12.20/docs/dev-tools/backends/nix.md#project-flake)
explains why the first and third rows can look the same when checking
only the executable. No host hook or machine-wide Nix setup was needed.

### Review after a release

The change from v2026.12.11 to v2026.12.12 added `mise skills upgrade --bump`
without adding a command. From v2026.12.18 to v2026.12.20, check the new
`mise shell --flake`, `mise shell --no-flake`, `mise audit --inactive` and
`[flake]` alongside the [agent documentation](https://github.com/jdx/mise/tree/v2026.12.20/docs/agents).
The bundled skills tree stayed unchanged across that second comparison.

For each relevant gap, check the capability map and tagged manual first.
Compare existing and native routes on a matching binary before changing
guidance. Add a discovery scenario for a demonstrated need. Prefer an
official guide when it works and record the reason for local advice.

## Official mise integrations

Review both the release and main. The two mise tree requests are recursive.
In the JSON inventory, `plugins` and `main_plugins` map each marketplace
path to its file digest and each plugin manifest path to its **plugin
directory** digest. This includes hooks, adapters and guides even when
the version stays unchanged. A move shows as removal and addition.
Inspect matches manually, including examples named plugin.json. A
missing directory or truncated response makes the review incomplete.
A source change alone says nothing about installation or activation.

The first review compared [v2026.12.10](https://github.com/jdx/mise/tree/v2026.12.10)
(no plugin manifests) with [main at 5902b8d](https://github.com/jdx/mise/tree/5902b8d72b4f87e45fff05d6c7e8071e29e934ac).
Only those plugin fields were recorded. [v2026.12.19](https://github.com/jdx/mise/tree/v2026.12.19/packaging/claude-code/mise)
and that main revision shared Claude 1.0.1 and both marketplace files.
Check the SessionStart hook and its shell environment changes separately
from the Codex guide.

### Candidate review

Open pull requests are outside the release and main comparison. At each
review, check [mise #17618](https://github.com/jdx/mise/pull/17618) separately
until it closes. Record the state and head before comparing the manifest,
marketplaces and guide with the [evaluated revision](tooling-evaluation.md#reproduce-the-first-pass).

```sh
gh pr view 17618 --repo jdx/mise --json state,headRefOid,mergedAt
```

On 2026-12-27 the [candidate guide](https://github.com/jdx/mise/blob/a51e7b99eb3f578d549fa8eddf27fc3d4255111e/packaging/agents/mise/skills/mise/SKILL.md)
and manifest had changed since the pilot despite an identical Codex
marketplace file. The guide requires a successful
`mise --cd / env --require-trust --paths` before project lookup. The
released 2026.12.18 and 2026.12.19 binaries both rejected this option
with exit 2. Stop there
when testing that candidate. Recheck a compatible release before repeating
the installed plugin comparison. Do not copy Claude hooks into Codex.

### Check the selected manual

In a fresh home, use one absolute binary with offline mode. Compare its
version with the tool, version and path from `mise --cd / skills ls --json`.
Check the actual guide and bundled docs. Repeat from a nested directory of
a disposable project. Inspect `mise status --json` locally for the working
directory and loaded config. Keep environment values out of the report.

With both releases the initial guide belonged to mise and matched the
binary version. Their entry pages were identical but bundled docs differed.
A synthetic project declared a different skill named mise with source
`path:guide`. Before trust, project listing failed. After trusting only
the fixture, the default ignored experimental skills with a warning.
With `MISE_EXPERIMENTAL=1`, the local guide won. Project sync linked that
guide and global sync in the same disposable home linked the builtin.
An existing unmanaged directory survived a successful sync with a warning.
Check link targets and ownership records independently of the listing.
Neither establishes which guide an agent reads.

In 12 isolated Codex 0.180.0 profiles, cross the two candidate revisions
above with descriptions hidden or shown and three project layouts. A
regular local skill and a directory link to the 2026.12.18 builtin each
exposed `mise`, `mise:mise` and `tooling:mise` together. With only SKILL.md
symlinked, the plain name disappeared in all four profiles. The builtin
and the candidate shared the same description despite different content.
Use the directory link and confirm the resolved source in the prompt.
This was a catalog check without a model, hooks or MCP.

Keep the local need-based entry points, project ownership checks and
cross-tool verification. Prefer the installed manual for command syntax.
The [replication](tooling-replication.md) found the same native mechanisms
with descriptions visible or hidden. The [pilot](tooling-pilot.md) tested
[optional MCP](https://github.com/jdx/mise/blob/v2026.12.19/docs/mcp.md)
separately. Keep it project-scoped and opt-in. Tool restrictions alone
do not cover resource reads. Repeat these comparisons independently when
the host or upstream guide changes.

## Triage and acceptance

1. Investigate a changed tree at the same tag or a removed skill first.
   Check the source, packaging and active links. An API error or truncated
   tree is an incomplete observation. Never interpret it as removal.
2. A release with an unchanged skills tree deserves a targeted compatibility
   check. Inspect release notes and help for commands the local project uses.
   A changed skills tree includes edits to supporting files. Review the
   complete diff before removing duplicate local advice.
3. A change to main_skills alone is an early warning. Keep released behavior
   and development-branch behavior separate. For a first skills directory,
   inspect its contents and confirm distribution through the selected backend.
   Check mise's docs tree separately because the builtin guide embeds docs.
4. Reproduce relevant behavior with the pinned version and an isolated candidate.
   Observe release-age policy independently from detection. Record a minimal
   failing example, version range, expected result and removal test for each
   local workaround. Keep project names, credentials and host paths private.
5. Update only reviewed fields in the inventory from the JSON observed values.
   Review the diff, run the offline suite and compare again. Keep deferred
   findings visible. If plugin content changes, follow the repository's
   versioning and installed-plugin checks. Revert the affected inventory and
   guidance together if a regression appears.

### Regression probes

For changes to discovery or integration advice, compare the
[tooling scenarios](../scripts/tooling-scenarios.md) before and after the edit.

- Compare mise's effective tools in the shell, hook and agent. In a linked
  worktree verify both Git status and resolved skill targets after switching
  profiles. A reduced inventory is unsafe for pruning shared exclusions.
- Verify discovery with a refreshed host catalog. A visible skill does not
  prove selection. Try a focused task, a cross-tool task and an unrelated task.
- Stage a failing shell change, repair only the working copy and inspect the
  actual hk plan. Verify preservation of both snapshots and a cache miss after
  changing a relevant input.
- With Pitchfork, distinguish a declaration from a registered service. Check
  readiness, restart behavior and an unaffected peer in a second worktree.
- With Usage, compare valid and invalid arguments. Check refused and errors
  in explain JSON even when the process exits successfully.
- With Arbitre, compare expected and executed jobs. A missing required job,
  a failed run or a different outgoing revision must prevent CI reuse.

The feed tracks the root skills directory, the released source tree,
mise's released docs and its agent plugin trees. It does not detect republished binaries with identical
source, changes in external packaging or every intermediate release. Recheck
the installed files and skill catalog when advancing the baseline. The age of
a guide alone is insufficient evidence of an error.

## Independent behavior probes

Follow the [evaluation protocol](tooling-evaluation.md) for the initial discovery matrix and [roadmap](../ROADMAP.md) for runner qualification.

Use fresh agents with separate fixtures and no prior conclusions. Give each
one the user request, the relevant checkout and the catalog as presented by
the host. Record the first guide opened, references read and decision made.
Use a fresh agent for a repeat. Inspect diffs and rerun checks independently.

The Codex 0.180.0 installation probe exposed names and paths without the
skill descriptions in an isolated profile. Recheck after a client upgrade.
The local model stub in `plugin-test` verifies visibility and explicit
invocation. To evaluate implicit selection, replay the natural prompts with
independent agents. Repeat a miss with the guide explicitly supplied.

| Request                                                | Acceptance evidence for the evaluator                                                                                               |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| Clean up skill discovery in two linked worktrees       | Both Git statuses are clean, expected targets resolve, a manual guide survives and the agent distinguishes links from discovery     |
| Diagnose successful sync with a missing official skill | A same-name tracked directory is identified and preserved in read-only mode                                                         |
| Fix a hook that fails only in a linked worktree        | The step reaches the intended repository and the staged and unstaged versions of another file survive                               |
| Explain a green check after an invalid edit            | Warm and uncached results are compared, and one bad file still fails beside a good file                                             |
| Enable a required job on pull requests                 | Replay both events, compare lint, respect existing permissions and distinguish documented branch policy from an unresolved conflict |
| Assess a green job with an allowed failing step        | The failed required check prevents a claim of revision coverage                                                                     |
| Audit a workflow spanning all three tools              | Compare a stale cached check and a list-only CI task against a real failure, preserving the original checkout                       |
| Translate an unrelated text file                       | No tooling guide is needed                                                                                                          |

For a coordinator comparison keep the task and starting inputs identical
and vary only catalog availability. Track task outcomes separately from
how many guides were read. A single pair cannot establish a general speed,
quality or context advantage.

For a greenfield test, start each agent from the same tiny Node project with
one passing test. Ask for documented setup, a pre-commit hook, a shared check
and a workflow covering pushes and pull requests. Keep the catalog format fixed.
Repeat with fresh agents and reverse the launch order. Include focused
requests as negative controls. Check the selected guides separately from
the quality of the resulting project.

Rebuild each submission from tracked inputs in a clean shell. Reject a broken
test and a malformed workflow separately, then repeat with each failure
staged and the working file repaired. Verify both file versions survive.
Record local checks separately from hosted CI. Compare elapsed time, peak
input growth and cumulative uncached input using the same measurement window.
