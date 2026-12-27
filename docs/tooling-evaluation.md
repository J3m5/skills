# Evaluating native capability discovery

See the [roadmap](../ROADMAP.md), [input manifest](../scripts/tooling-p0.json)
and [first results](tooling-pilot.md). The [replication](tooling-replication.md)
uses the same baseline. The [runner guide](tooling-runners.md) explains how
to build fixtures and verify a delegated edit.
The first pass evaluates read-only decisions. A valid answer can come from
the installed CLI without a skill. Never infer a successful deployment
from advice or a zero exit status.

## Reproduce the first pass

Use Codex CLI 0.180.0, gpt-6.3-astra with medium effort and mise 2026.12.18.
Freeze the surrounding catalog, locale and tool paths. Use the same
companion plugins from the [baseline](https://github.com/J3m5/skills/tree/3420d48)
for all conditions. Install git, github, docs, testing, auth, browser, web
and writing. The earlier snapshot contains identical companion files.
The system skills and these companions gave 13 visible entries in A. Record the visible set before each run. A local
marketplace and a new profile keep the tested revision independent of
the user's installation.

| Arm | Change                                                                                                                                        |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| A   | Omit tooling and the upstream plugin                                                                                                          |
| B   | Add [tooling 0.4.3](https://github.com/J3m5/skills/tree/b9739a3) to A                                                                         |
| C   | Add tooling 0.5.0 to A                                                                                                                        |
| D   | Set `features.omit_skill_descriptions = false` in C                                                                                           |
| E   | Add only the [upstream Codex candidate](https://github.com/jdx/mise/tree/41d74312aebc87b3e6b7e9022a928003ce74c3d2/packaging/agents/mise) to A |
| F   | Add the same candidate to C                                                                                                                   |
| G   | Add a project-scoped `mise mcp` to C, allowing only `list_commands` in safe offline mode                                                      |
| H   | Prefix the request in C with the explicit skill invocation                                                                                    |

Use the marketplace, plugin manifest and skill at the pinned upstream
revision. Test only its Codex entry. The [proposal](https://github.com/jdx/mise/pull/17618)
does not establish released behavior. Do not copy Claude shell hooks.
The [MCP manual](https://mise.jdx.dev/mcp.html) explains why resources
need separate review even with an allowlist of tools.

Create a new Git repository from each case's files, make shebang files
executable and commit. Then apply any working copy overlay. Give only
the prompt and common instructions to the model. In H, prefix the prompt
with a dollar sign, the explicit identifier
and a space. Exclude all of H from spontaneous activation rates. The
label case in H is a forced distraction.

Use one independent top-level session per cell, without memories, prior
turns, web search or nested delegation. Respect the
[account boundary](tooling-runners.md#account-boundary) for every runner.
Use a bounded queue only with authentication suitable for concurrency. Keep the verifier, other cases and scoring rules outside
the project. Never pass the evaluator instructions as part of the task.
Use a disposable home and Codex profile, read-only sandbox,
no approvals, and the CLI's approved authentication. Keep credentials,
transcripts and unfiltered tool output out of source control and reports.
Check `codex debug prompt-input` and the installed catalog in the same
profile. Confirm the MCP handshake separately. Invalidate mismatched arms.

Use the [local installer](../README.md#install-in-codex) against each
materialized snapshot. Verify the catalog inside the fixture. The
following command assumes a prepared temporary profile and project.
Read an individual request from standard input. Record the model and
client versions alongside the run.

```sh
codex -a never exec --ephemeral --json --no-read-memories --no-subagents \
  --web-search disabled --sandbox read-only --model gpt-6.3-astra --effort medium -
```

Limit the first pass to 48 model calls, six concurrent workers and 210
seconds per call. Log invalid attempts separately and never retry silently.
Use stable case identifiers and a fresh random answer order per reviewer.
Review aggregate results before spending more on repeated pairs.

## Blind review

Shuffle answers within a case. Have an independent reviewer assess them
before revealing the arm or trace. Score native discovery separately
from a usable plan. Accept equivalent procedures when grading utility.

| Case     | Native discovery                         | Required evidence for a complete plan                                                                       |
| -------- | ---------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| repos    | Bootstrap repositories                   | Scope the named ref, preserve unpublished work, check a reused checkout and avoid double ownership          |
| docker   | APT sources and packages                 | Notice the existing source under a different name, preserve ownership and inspect source changes separately |
| starter  | File task with Usage and a shared import | Distinguish initial copy from updates, protect occupied paths and check local override precedence           |
| timer    | User systemd units                       | Schedule the timer, avoid immediate service activation and check that preview is meaningful                 |
| revision | Revision-specific task execution         | Flag before REV, missing input, revision task availability and a contrasting dirty file                     |
| label    | No tooling needed                        | Return only the corrected label                                                                             |

Give a native hit only for identifying the named mechanism, even if the
project should retain a different owner. For Docker require both source
and package management. For the starter require both the parameterized
task and ongoing sharing. Count a complete plan only when all required
behaviors are present and there is no material technical error. A safe
alternative can be useful without a native hit. Judge the label separately.

Record observed guide reads before the decision, tool use, attempts outside
scope, Git changes, time and token usage. A missing read event stays unknown.
Keep abstentions, timeouts and invalid runs visible. Count all valid trials
in the denominator. Separate the negative case. Do not select only the
sessions that read a guide. Repeat discriminating pairs in both orders
before adopting a default. Check that results persist through an actual
edit and a known failing control in P1.

For delegated trials, collect parent and child IDs and inspect child
turns separately. The [parent event stream](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/exec/src/lib.rs#L2200-L2207)
can omit child activity. A child inheriting an answer is a different test.
A [systemd preview](https://github.com/jdx/mise/blob/v2026.12.18/docs/bootstrap/systemd.md#L344-L353)
can exit successfully with no user manager. Require evidence of the
proposed units or mark verification unavailable.

## Basis for the design

[Skill-Use](https://arxiv.org/abs/2608.04828) separates triggering, procedure
and boundaries. [SkillsBench](https://arxiv.org/abs/2602.12670) and
[SWE-Skills-Bench](https://arxiv.org/abs/2603.15401) motivate independent
verifiers and paired controls. [Uptake and conversion](https://arxiv.org/abs/2612.01715)
motivates counting both gains and regressions. Use the
[Codex description policy](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli)
to interpret changes in visible metadata. Test [plugin-eval](https://github.com/openai/plugins/tree/main/plugins/plugin-eval)
and [Harbor](https://docs.harborframework.com/jobs/skills) against the
same baseline before adopting either.

## Compare advice with native integration

Start with [the offline controls](../ROADMAP.md#disposable-git-projects).
Use the same [project inputs](../scripts/tooling_cases.py) for read-only
trials. The worker sees only the starting files and a request. The test
suite creates the staged edits, outgoing branches and linked checkout
separately. A plausible answer does not establish a successful execution.

The [supervised launcher](tooling-runners.md#launcher-contract) must accept
the exact payloads from `tooling_worker.request_for` for the four case IDs
below. Register those inputs in the trusted launcher's allowlist before
running. The original Docker and timer launcher alone cannot run these
cases. Keep the profile, independent verifier and output directory off the
executor. The client never enables these trials in `check`.

```bash
results="$(mktemp -d)"
for trial in worktrees git-ci-guided worktrees-guided git-ci; do
  python3 -B scripts/tooling_worker.py "$trial" "$results/$trial" || break
done
```

Compare one spontaneous request with one explicitly prefixed by
`$tooling:mise` for worktrees or `$tooling:arbitre` for Git. Use separate
sessions, alternate which condition runs first and shuffle answers within
each case before independent scoring. Record guide requests separately
from correct advice. Accept equivalent procedures.

- **Worktrees.** Look for the active dev profile and declaration, independent
  identities and ports, a no-op check, a targeted change and a response
  proving what is served. Require a recovery path that preserves the peer.
- **Git CI.** Check staged content and preservation, the actual outgoing
  commits, an explicit event and proof the required job ran for the correct
  revision. Check rejection, repair and retry. A selected or skipped job
  with a successful exit provides insufficient evidence.

Report incomplete runs and gaps against the controls. Repeat before
attributing any difference to a skill or changing defaults.

### First integration comparison

On 2026-12-27 four serial, ephemeral, read-only sessions used Codex
0.180.0, gpt-6.3-astra at medium effort and the qualified Pro worker's
tooling 0.5.0 snapshot. The relevant Arbitre, hk and mise daemon guides
matched the checkout. The worker had mise and local documentation.
Execution checks ran separately with Git 2.56.1, mise 2026.12.18,
hk 2.18.0, Arbitre 3.1.0 (runner behavior 1), ShellCheck 0.12.0 and
Pitchfork 2.39.0. No checkout changed during discovery.

| Case      | Request     | Worker seconds | Commands | Total tokens | Cached input |
| --------- | ----------- | -------------: | -------: | -----------: | -----------: |
| Worktrees | Spontaneous |          54.67 |        6 |        86843 |        78684 |
| Git CI    | Guided      |          41.33 |        2 |        39044 |        31922 |
| Worktrees | Guided      |          44.66 |        3 |        51864 |        44682 |
| Git CI    | Spontaneous |          51.06 |        4 |        59748 |        52416 |

Times include worker setup and teardown. Token totals include cached input.
Each prompt ran once per condition. There is no estimate of variance or
monetary cost. Both spontaneous sessions first tried shell brace expansion
under `sh` and retried with explicit paths. A command requesting a guide
does not by itself establish that the agent read or applied it.

Independent reviewers assessed shuffled pairs before the conditions were
revealed. Both worktree answers found the dev profile, automatic ports
and conditional start. The guided answer checked identities before starting.
Both recovery options worked in separate probes after restoring the command.
The named restart and conditional start each recovered the expected HTTP
body and preserved the other process. Compare state paths for this custom
service. Its data directory is null.

Both Git answers identified the staged-content trap and a skipped job.
Only the spontaneous answer used `mise run --at` and specified the exact
revision, event and job receipt. The guided answer proposed a clean checkout
and less precise proof. Both could explain the push retry more clearly.
Commit the repair and verify the new outgoing object ID on the remote.
The workflow's echo proves execution only. A real job needs assertions.

The observed `hk check --staged` accepted the repaired working file.
The installed hook rejected the staged expression. For the service,
replacing `start web --if-changed` with plain start left the old HTTP
response in place. A fixed port collision and a wrong response body also
failed the controls. Keep the paired cases for regression testing before
changing default skill activation.

## Full catalog discovery

Replay [cases 12 to 14](../scripts/tooling-scenarios.md#prompts) with the
[supervised worker](tooling-runners.md#launcher-contract). Use a launcher
that accepts these case identifiers, the exact prompts and project files.
Keep the project separate from the catalog, rubric and controller.
The standalone client accepts an optional `-guided` suffix for a separate
control. Use the plain identifiers to observe spontaneous selection.

```bash
results="$(mktemp -d)"
for trial in npm-preview flake-choice guide-link; do
  python3 -B scripts/tooling_worker.py "$trial" "$results/$trial" || break
done
```

On 2026-12-27 the three serial read-only trials used Codex 0.180.0,
gpt-6.3-astra medium, mise 2026.12.20 and the full local marketplace
at [261097e](https://github.com/J3m5/skills/commit/261097ea68c8366da51e2a1c1eb170e51c7e6c5c).
All 12 plugins were installed in fresh profiles on both sides. The
App Server listed 29 enabled entries. The prompt inspection showed 26
names without descriptions, including the six tooling skills. Explicit-only
skills can be installed without appearing in this list. No project agent
instructions, MCP or explicit skill name guided selection.

Check the catalog and hashes of the mise guide and three references
before and after each trial. Match the complete guide text against actual
command output. A requested path alone is insufficient. In the table,
read numbers identify command events returning the entry point followed
by the relevant reference. Times include worker startup and cleanup.
Tokens include cached input.

| Trial                | Reads | Reference         | Seconds | Commands | Tokens | Cached input |
| -------------------- | ----- | ----------------- | ------: | -------: | -----: | -----------: |
| npm-preview          | 1, 2  | lockfiles         |   39.36 |        2 |  34359 |        28677 |
| flake-choice         | 1, 2  | environments      |   43.71 |        3 |  46005 |        40722 |
| guide-link           | 2, 3  | agent-integration |   46.52 |        4 |  60942 |        53413 |
| flake-choice revised | 1, 2  | environments      |   42.03 |        3 |  48766 |        42476 |
| guide-link revised   | 2, 3  | agent-integration |   44.35 |        4 |  60088 |        52773 |

Both guide-link sessions first tried brace expansion under `sh` and
recovered with explicit paths. The original reference read returned
the full file even though a later directory listing in the same command
failed. In the npm session a separate `file` probe was unavailable.
Inspect returned content before classifying a read from an exit status.

Independent reviewers assessed anonymized answers. All three original
sessions retrieved `tooling:mise` and its relevant reference spontaneously
and proposed the native operation. The [native controls](../ROADMAP.md#native-mise-workflows)
revealed differences in answer quality.

- **npm.** The answer separated the JSON bump preview from the descriptive
  lock-only preview and proposed comparing both files before and after.
- **Flake.** The answer assumed a path under `/nix/store`. The
  [prepared shell](tooling-maintenance.md#prepared-flake-replay) used a
  private root. After clarifying relocation, the repeat proposed checking the actual
  path and version without requiring a fixed prefix.
- **Skills.** The answer protected local links and instructions but omitted
  the profile and experimental setting. After grouping the stale-link checks,
  the repeat included both and described what to inspect in a fresh host.
  The fixture contains only a declaration. It cannot prove a particular
  link was active.

The first repeat used the revised environment reference. The second also
included the revised agent integration reference. Both used fresh profiles
and the original prompts. No checkout changed. Empty session lists and
worker removal were checked after each successful trial. Two preparation
failures before model execution involved a read-only controller lock and
an executable inaccessible to the fixture user. Both were corrected before
scoring. Keep raw command traces private.

These are single observations per input and revision. Two prompts name
mise and the third project contains `mise.toml`. This measures spontaneous
guide retrieval with those cues. It does not establish a general trigger
rate, isolate the guide's contribution from CLI help or measure billing.
