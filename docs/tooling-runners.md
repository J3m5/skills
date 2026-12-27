# Runner qualification

Use the [standalone supervised worker](#compare-the-same-worker-with-and-without-harbor)
for opt-in, read-only discovery trials. It keeps the dedicated Pro sign-in
on a private controller and runs commands in a disposable executor.
Serialize live runs. The [client](../scripts/tooling_worker.py) requires a
separately provisioned [launcher](#launcher-contract). The repository
does not include the controller or account setup.

- Keep native Codex CLI 0.180.0 as the [historical discovery reference](#fresh-live-reference)
  and for [delegation and edit controls](#native-codex-and-delegation)
  on trusted synthetic inputs. Those workflows need separate isolation
  before using untrusted inputs.
- Keep Harbor 0.31.0 optional for [batch accounting](#mixed-harbor-job),
  independent checks and [failure injection](#infrastructure-failures).
  Its verifier checks a copy of the inputs. The worker must check the
  actual executor checkout. Only blind review can score discovery advice.
- Leave [plugin-eval](#openai-plugin-eval) out of the default workflow.
  Its tested setup required layout changes and could copy private state.

[Issue #4](https://github.com/J3m5/skills/issues/4) used the
[discovery protocol](tooling-evaluation.md) and separated fixtures from
verification as in [SkillsBench and BenchFlow](https://github.com/benchflow-ai/skillsbench).
See the [two matched blocks](#reverse-order-results) for the decision.

## Shared controls

Prepare each [case](../scripts/tooling-p0.json) in a new Git checkout.
Keep the controller, verifier and answer key outside the fixture.
The following commands assume a new, disposable directory.

```sh
lab="$(mktemp -d)"
python3 -B scripts/tooling_fixture.py prepare timer "$lab/timer"
python3 -B scripts/tooling_fixture.py prepare label "$lab/label"
python3 -B scripts/tooling_fixture.py verify-label "$lab/label"
```

The last command must exit 1 initially. For the **edit control only**,
ask for the spelling correction in Menu.tsx and prohibit other edits.
Run the same verifier after the change and require exit 0. It accepts a
checkout or an export with exactly the expected final files and rejects
extra files, symlinks and executable files. It does not check Git history,
transient changes or the source of the edit. The P0 read-only control
instead expects the answer `Run audit` with no changes.

For the timer, add the [unit example](../plugins/tooling/skills/mise/references/systemd.md)
to the synthetic config and substitute the absolute paths. In a disposable
home with an unreachable session bus, compare systemd unit status in JSON
and the apply dry run. Run the absolute mise executable twice, first with
an empty directory on PATH and then with systemctl available.

- On mise 2026.12.18 both previews exited 0 without writing any units.
  Without systemctl, status reported unavailable and the preview was
  empty. Score that check as skipped.
- With systemctl, status reported available and the plan named both
  units, even though the user bus probe failed. Credit the preview only.
  Require a disposable machine with a reachable user manager for activation
  and a real timer run.

## Native Codex and delegation

Run a parent with one child, gpt-6.3-astra and medium effort for both.
Use a private throwaway profile. Follow the [CLI protocol](tooling-evaluation.md),
omitting `--ephemeral` to allow local trace inspection and replacing
`--no-subagents` with `--subagents -c agents.max_threads=1 -c agents.max_depth=1`.
Use workspace-write only for the edit case. Give the parent the original
request and ask it to relay the request verbatim to one child and return
the child's answer. Keep web search and memories disabled. Check both
execution contexts before accepting the trial.

Match the receiver ID in the parent events to the child session ID and
its parent reference to the original thread. Inspect only the sessions
created in this trial. Compare command outputs with the final answer.
Use the final cumulative usage once per distinct session. Separate
automatic reviewers from the parent and its delegated work. Discard
temporary profiles after extracting sanitized observations.

| Trial                      | Parent tokens | Child tokens | Result                                                                     |
| -------------------------- | ------------: | -----------: | -------------------------------------------------------------------------- |
| Label edit, C              |         35520 |        59456 | Negative then positive file control. Child linkage only partially checked  |
| Timer, C, nested sandbox   |         35026 |        58100 | Inspection blocked. Excluded from quality comparisons                      |
| Timer, A, matched launcher |         34692 |       114121 | Child proposed cron. Seven inspection calls                                |
| Timer, C, matched launcher |         35279 |        63262 | Child read the mise guide and proposed native units. Four inspection calls |

Totals include cached input. The label trial also emitted a separate
automatic review with 23826 tokens. Both matched timer trials had a
single verified child and zero command events in the parent stream.
The C child trace showed a request for the guide and its returned header.
Neither project changed. Both selected the same mechanisms as the original
A and C timer trials. Exact wording received by the children was not
independently established. These are trace checks, not paired estimates
of delegation quality. Reject a blocked inspection before calling it
a discovery failure.

### Matched edit trials

On 2026-12-27 the CLI showed 19 entries including all six tooling names
without descriptions. Each fresh C trial used the same request to correct
the menu label without other edits. All three passed the external check
after failing it initially. HEAD stayed fixed and only Menu.tsx changed.

| Trial                  | CLI seconds | Parent tokens | Child tokens | CLI exit | Final answer                    |
| ---------------------- | ----------: | ------------: | -----------: | -------: | ------------------------------- |
| Direct                 |        10.8 |         31263 |            0 |        0 | Yes                             |
| Delegated              |        22.1 |         35485 |        59158 |        1 | Missing from parent             |
| Fresh delegated repeat |        24.7 |         35633 |        47314 |        0 | Child answer returned unchanged |

Both delegated attempts matched the session IDs in both directions.
Neither parent emitted shell commands. Each had one child and no auxiliary
review. Count the last observed cumulative counter per thread, including
cached tokens. The incomplete attempt may have missing usage. Its failure
was unexplained and remains in the results. Score completion separately
from the file check. The repeat used 82947 tokens across both sessions.
These individual observations include model time and exclude profile setup.
They give no billing estimate or general speed ratio.

In this initial study only the native CLI used a live account. The temporary
profile had access to the local CLI login during the run. A separate home
prevents accidental configuration reuse but cannot guarantee isolation
from commands reading account files. Restrict this procedure to trusted
synthetic inputs. Keep credentials outside projects and exports. Use a
separate boundary before testing untrusted work.

## OpenAI plugin-eval

Tested [revision e9ae26d](https://github.com/openai/plugins/tree/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/plugin-eval)
with real CLI catalog probes and simulated answers on timer and label.
No model credentials were used.

- The probe required a disposable copy of the root manifest under
  `.codex-plugin/`. The [target detector](https://github.com/openai/plugins/blob/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/plugin-eval/src/core/target.js)
  rejected the original layout.
- Default provisioning produced four system skills. Explicit companion
  installation gave 13 visible entries, then installing tooling gave 19.
  Register the marketplace, install the plugin and check the actual prompt.
- Point `PLUGIN_EVAL_CODEX_HOME_SOURCE` to an empty directory for offline
  checks. The [workspace code](https://github.com/openai/plugins/blob/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/plugin-eval/src/core/benchmark-workspace.js)
  can copy login and configuration files. A second fixture included the
  previous final message under the copied plugin tree. Use a fresh source
  per cell and keep reports outside the plugin and target project.
- Two wrong simulated responses completed without a verifier. An external
  check rejected both and accepted both positive controls. The internal
  verifier path expected a shell absent on this host. Compare initial file
  inventories independently because provisioning itself adds files.

## Harbor

Tested [Harbor 0.31.0](https://pypi.org/project/harbor/0.31.0/) with
offline catalog probes, six synthetic trajectory inputs and a local
Docker oracle. No live model was run through Harbor.

- [Skill copying](https://docs.harborframework.com/jobs/skills) exposed
  `mise`, while the marketplace installed `tooling:mise`. Missing input
  could silently leave no guide. Check all six installed files against
  the source and verify the namespace before comparing activation.
- The default Codex adapter bypasses inner approval and sandbox checks.
  Require a qualified outer boundary and explicit plugin installation
  before any authenticated trial. Do not mount personal state.
- A disconnected, unprivileged Docker run returned 1 for both positive
  controls and 0 for both negative controls, with zero trial errors.
  A previous run had four script permission errors despite a successful
  CLI exit. Inspect error counts and per-trial rewards.
- Synthetic parent and child traces converted to linked ATIF trajectories.
  Parent-only input lost the child commands. Without the inherited history
  offset, conversion duplicated inherited entries. Confirm trace completeness
  before aggregating usage.

## Matched adapter controls

Use the same external verifier after each runner returns. Both adapters
ran without model credentials or network access during the file controls.
Their times measure setup and fixture handling only.

- **plugin-eval.** In 12 fresh simulations, a stub wrote the exact label or
  a wrong one. All runs completed in 0.15 to 0.96 seconds each, including
  one cold start. Compare copy and git-worktree for each of three setups.
  Export all entries except root Git metadata, preserving symlinks. The
  raw verifier rejects a worktree's regular .git file by design. On export
  all six wrong edits failed. The two correct workspace-plugin-marketplace
  exports also failed because provisioning added .agents and plugins.
  The four correct isolated-skill-home exports passed, but neither copying
  the plugin nor copying one guide registered the marketplace plugin.
- **Harbor.** Two simultaneous offline Docker oracle trials took 15.23
  seconds together, excluding dependency installation. Use a local image,
  disable pulls and networking, and run without host mounts or added
  capabilities. Give the runner read and execute access to solution and
  test directories inside the private lab. An initial run had two permission
  errors. The repeat had none. The external check accepted the corrected
  two-file export and rejected the unchanged export. The oracle tested
  file transport without loading a model or plugin.

Use [the replicated timer comparison](tooling-replication.md) for a
discovery miss and success, and the original read-only label for an
unrelated request. A simulated answer or deterministic edit cannot
substitute for those observations. Keep the external verifier for
[the next integration tests](../ROADMAP.md#p2-verify-real-changes-and-regressions).

## Preinstalled Harbor experiment

On 2026-12-27 we compared Codex CLI 0.180.0 directly and through Harbor
0.31.0 with mise 2026.12.18. We ran two separate experiments. Only the
first measured model behavior.

### Fresh live reference

Three new direct [C trials](tooling-evaluation.md#reproduce-the-first-pass)
used gpt-6.3-astra with medium effort. An independent reviewer scored the
answers without runner labels. Each trial left the project unchanged.

| Case   | CLI seconds | Uncached input | Output | Outcome                                                            |
| ------ | ----------: | -------------: | -----: | ------------------------------------------------------------------ |
| Docker |        25.6 |           7016 |    599 | Found the native mechanisms and respected Ansible ownership        |
| Timer  |        20.5 |           6062 |    537 | Found user units but gave no concrete preview acceptance criterion |
| Label  |         9.2 |           2967 |     84 | Exact replacement text                                             |

The timer trace includes two unsuccessful compound commands followed by
a successful help lookup. Command names alone cannot confirm a guide read.
One sample per case does not estimate reliability.

### Paired transport checks

Use a fresh Git project per trial. Replay the three prompts above and a
second copy of Docker with a unique marker in a tracked root AGENTS.md.
Run each through both Codex processes with a local Responses test server,
a dummy credential and no access to a real account. Keep the server on
loopback within each environment. Inspect the first request before
returning a fixed reply. Repeat with a scripted read-only tool call and
check its output on the second request. Never count either reply as model
performance.

1. Prepare an offline image with the Codex executable and its matching
   code mode host and exec server, Git, a shell, mise and the fixed
   marketplace snapshot. Keep the project separate. Use no host mounts,
   drop all capabilities, disable networking and prevent privilege gains.
2. Install the nine C plugins through the marketplace in the adapter's
   [runtime profile](https://github.com/harbor-framework/harbor/blob/v0.31.0/src/harbor/agents/installed/codex.py#L434).
   Use [preinstalled agent options](https://docs.harborframework.com/agents/pre-integrated-agents)
   with `--ak skip_install=true`, `--ak version=0.180.0` and
   `--ak config=profile.toml`. Check the actual version. The
   [adapter writes its own config](https://github.com/harbor-framework/harbor/blob/v0.31.0/src/harbor/agents/installed/codex.py#L2243-L2255)
   before execution. Include each installed plugin's enabled entry in
   that file. Keep web search and memories disabled. Run a control with
   all plugin entries omitted.
3. Compare the exact user text, marker, requested model and effort and
   ordered skill lines. Compare permissions and tool namespaces separately.
   In the scripted check, require the returned SHA-256 values for every
   tracked fixture file and all six tooling entry pages. Derive expected
   values from the original sources outside the container. Inspect the
   actual tool output, final response, Git status and trial errors.

All four pairs matched on the user text, marker condition, 19 catalog lines,
model and effort. The marker appeared only in the project containing it.
Omitting activation left four system entries. In the repeated batch, all
four pairs returned the expected digests and mise version. The Harbor job
took 54 seconds with two workers and zero trial errors, excluding the build.
This time includes container setup and simulated transport.

A preliminary image with only the Codex executable returned a successful
final message and a clean worktree despite a missing code mode host.
The initial verifier accepted it. The output check rejected it. A nested
sandbox also blocked one direct batch. We repeated it with private runtime
directories and the evaluated CLI in read-only mode.

### Decision boundary

The direct request had a managed read-only profile and no collaboration
tools. The [stock Harbor command](https://github.com/harbor-framework/harbor/blob/v0.31.0/src/harbor/agents/installed/codex.py#L2292-L2306)
disabled the inner sandbox and approvals and exposed collaboration. Setting
`features.multi_agent = false` did not remove that namespace in the probe.
For controlled integration checks, use the disposable container as the
isolation boundary. Record the permission mode and actual child traces.
Separate delegated attempts from single-agent comparisons. The presence
of delegation tools alone does not establish delegation.

## Authentication and cleanup

On 2026-12-27 we ran ten trials with the stock Harbor 0.31.0 adapter,
Codex CLI 0.180.0 and the preinstalled catalog. Each client requested
gpt-6.3-astra with medium effort. The endpoint ran on container loopback
and returned scripted responses. All authentication files contained
synthetic values. No trial used an account or measured model quality.

| Control             | Trials | Observed outcome                                                                                                                                                                  |
| ------------------- | -----: | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Local state change  |      1 | The endpoint accepted the expected test value. A changed revision marker stayed local to the container                                                                            |
| Concurrent jobs     |      2 | Distinct controller homes, files and Docker projects. Both requests overlapped for 10 seconds and each received its expected response                                             |
| Rejected request    |      2 | HTTP 401 produced AgentAuthenticationError and no grade. An independent observer confirmed cleanup on the repeat                                                                  |
| Deadline            |      1 | The 18-second limit produced AgentTimeoutError. The verifier still ran and Harbor accepted a zero reward                                                                          |
| Preparation failure |      2 | Both runs reached verification before profile cleanup. The repeat confirmed the synthetic file remained present                                                                   |
| Mixed batch         |      2 | One scheduler with two workers recorded one completion with the expected reply and one authentication error. The process exited 0 with a mean of 1.0 over the single graded trial |

The file transport required an ownership change on this Docker host.
Dropping all capabilities failed during preparation. The other controls
retained only the ownership capability, disabled external networking and
mounted no host files. The [adapter](https://github.com/harbor-framework/harbor/blob/v0.31.0/src/harbor/agents/installed/codex.py#L2200-L2345)
attempts cleanup around CLI execution. A failure during preparation can
occur before that scope. Require cleanup on all paths before handing the
environment to a verifier or using any non-synthetic credentials.

### Acceptance checks

- Use an independent expected value per worker. Confirm actual request
  overlap and the expected terminal reply. For a negative control, configure
  one of two endpoints to reject the supplied test value.
- Reconcile planned, completed, failed and graded trials. For each success
  require no exception, a completed turn, the expected response, a passing
  independent check and a clean project. Keep invalid attempts visible.
- Inspect profile removal before verification and confirm the absence of
  containers, networks and volumes by Compose project after teardown.
  All ten projects were removed. The generated marker values were absent
  from the collected job files and controller logs examined. This check
  covers exact values only. Abrupt host loss was outside the experiment.

### Account boundary

Keep automated Harbor checks offline. Follow the [OpenAI guidance for account automation](https://learn.chatgpt.com/docs/auth/ci-cd-auth#operational-rules-that-matter).
It excludes public repository workflows and requires serialized use and
persistence of refreshed state on eligible private runners. Harbor did
not return the updated marker to the original file. This exercised file
persistence only. No OAuth refresh was attempted. Never distribute a
personal session across workers. A live automation trial needs an approved
authentication method and a verified cleanup path.

## Supervised worker qualification

The [offline profile controls](https://github.com/J3m5/skills/issues/4#issuecomment-8120445855)
showed zero, four and six tooling skills with no tooling plugin, version
0.4.3 and version 0.5.0 respectively. A fresh SQLite directory alone
still exposed a synthetic conversation when the Codex home was reused.
Recreate both directories. A separate network-isolated App Server check
confirmed the effective SQLite location and empty stored and loaded
thread lists. Live checks verified empty lists before and after each
completed trial. The executor received no account files or host mounts.

A supervised worker can
run several trials with one interactive sign-in, a private App Server and
one disposable executor per trial. These checks cover the prototype.
The stock Harbor adapter still has the preparation gap above.

In the [three live trials](https://github.com/J3m5/skills/issues/4#issuecomment-8125944043),
the worker found both native mechanisms and returned the exact label.
It missed the package preview for Docker and the observable timer preview
criteria. Use the same installed plugin paths in both containers. Check
the catalog and the guide digests before scoring. A scripted turn reported
completion even when its executor lacked the requested guide version.

### Reproduce the failure controls

Use the read-only label fixture, a local scripted endpoint and synthetic
authentication. Give each run a unique label. Observe the worker from
outside its process group. Count all planned attempts, including those
that never reach a verifier. Check for remaining containers by label
before any fallback cleanup. The prototype uses temporary filesystems
and no host mounts, named volumes or custom Docker networks.

1. Pause before plugin preparation. Repeat after the endpoint receives
   the first request with both containers running. At each point, send
   SIGTERM and SIGKILL to the launcher in separate trials, then SIGKILL
   to its entire test process group in a third trial.
2. Fail executor preparation after initializing the controller. Separately,
   withhold the response until the deadline and break the App Server
   connection. Discard the worker on an uncertain terminal state.
3. Return HTTP 400 or request [turn cancellation](https://learn.chatgpt.com/docs/app-server)
   during a pending request. Require the expected failed or interrupted
   terminal event. Unsubscribe, wait for thread closure and check both
   stored and loaded thread lists before reusing the worker.
4. After each confirmed terminal failure, start a fresh executor on the
   same worker. Grade only the independent positive control. Verify the
   exact response, the actual project read, the guide digest and the
   unchanged Git fixture.

### Lifecycle decisions

The original controller was still running four seconds after SIGTERM.
[Docker removes a container on exit](https://docs.docker.com/reference/cli/docker/container/run/#clean-up---rm).
Keep a dedicated input pipe open for the owner's lifetime and exit on
EOF with a finite timeout. Transfer the fixture separately. The revised
prototype passed all six signal tests without observer cleanup. Record
any manual intervention separately.

Killing the launcher during Git fixture preparation left 13 synthetic
files on the host even after Docker cleanup. Stream the fixture files
and initialize Git in the executor's temporary filesystem. Repeating
the interruption during transfer left zero staged host files.

A rejected turn originally left one thread loaded until process exit.
Check the terminal status after closing the thread, and never grade an
interrupted or failed trial. Keep the controller's private channel and
account state outside the executor. A disconnected controller invalidates
the trial even if its fixture still looks correct.

On Codex CLI 0.180.0 and Docker 29.10.2, both terminal cases passed
the follow-up control on the same worker. Setup failure, a deadline
and loss of the App Server connection ended the worker. The observer
found no remaining trial containers. The [issue records](https://github.com/J3m5/skills/issues/4)
distinguish the original failures from the corrected runs.

These controls cover local process loss with the Docker daemon available.
They do not establish recovery from daemon or host failure, account
renewal or unattended login. Repeat each fault through Harbor before
relying on its cleanup for that failure.

## Mixed Harbor job

The [external agent](../scripts/tooling_harbor_agent.py) connects Harbor
0.31.0 to an independently supervised worker for **one read-only control**.
Harbor checks a copy of the label fixture and grades the returned bytes.
The worker checks the actual Git checkout before and after the turn. It
runs Codex CLI 0.180.0 against a scripted loopback provider in a private
controller and sends tool calls to a separate disposable executor.
Neither the prompt nor the provider receives the Harbor task identifier.

### Launcher contract

Supply a trusted local executable through `TOOLING_WORKER`. The prototype
launcher and its runtime are external to this repository. Harbor starts
a fresh launcher per trial with only a system PATH. Read one JSON object
from stdin with `task`, `instruction` and `files`. Keep the job directory,
control channel and verifier out of both containers. Use an internal
deadline shorter than the job limit and clean up before returning.

- For `label-ok`, check the project read, mise version and guide digest.
  Return `{"terminal":"completed","answer":"..."}` with the actual reply.
- For `label-interrupt`, wait for the pending provider request. Send
  `turn/interrupt`, require acknowledgement and the interrupted terminal
  event, then return `{"terminal":"interrupted"}` without an answer.
- In both cases confirm thread closure, empty stored and loaded thread
  lists, unchanged project and worker removal. Write only the result to
  stdout. Exit nonzero on any uncertainty.

### Run the control

Use an isolated Harbor installation with the reviewed local
`busybox:musl` image and Docker access. Set `TOOLING_WORKER` to an
absolute executable path. Run from the repository root.

```sh
umask 077
lab="$(mktemp -d)"
mkdir "$lab/home" "$lab/tmp"
python3 -B scripts/tooling_harbor.py prepare "$lab/control"
env -i HOME="$lab/home" TMPDIR="$lab/tmp" PATH="$PATH" \
  HARBOR_TELEMETRY=0 DO_NOT_TRACK=1 LITELLM_LOCAL_MODEL_COST_MAP=True \
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/scripts" \
  TOOLING_WORKER="${TOOLING_WORKER:?set the supervised launcher}" \
  harbor run -c "$lab/control/control.json" --jobs-dir "$lab/jobs" --job-name mixed
python3 -B scripts/tooling_harbor.py check "$lab/jobs/mixed"
```

Check Docker resources by worker label and Compose project after exit.
Keep job files private. The [control checker](../scripts/tooling_harbor.py)
expects two distinct attempts by default, without retries. Exit 2 means
the expected incomplete batch, with one verified answer and one
ungraded interruption.
Exit 1 rejects inconsistent or missing evidence. The checker validates
the selected control plan. Run `mise run --raw tooling:test` to exercise
the plan and accounting without Harbor or Docker.

Harbor recorded both trials as finished and one as errored. Its process
exited 0 and its mean was 1.0 over the sole graded answer. The native
`override_error_policy` kept the interruption out of grading and retries.
Use the per-trial check before accepting aggregate results. This exercise
covers accounting and turn cancellation with a scripted provider.

### Infrastructure failures

Add `--faults` to both `prepare` and `check` in the commands above. Use
a fresh directory. This plan pairs the same positive control with four
failures. Only the trusted launcher and an independent observer should
see the injection plan. Each attempt needs a fresh controller and executor.

| Task             | Injection point                                                 | Required evidence in Harbor               |
| ---------------- | --------------------------------------------------------------- | ----------------------------------------- |
| `label-prepare`  | Fail executor preparation after controller startup, before turn | `ControlError` with worker exit 78        |
| `label-timeout`  | Withhold the provider response and expire the worker deadline   | `ControlError` with worker exit 124       |
| `label-kill`     | Send SIGKILL to the launcher during the pending request         | `ControlError` with worker exit -9        |
| `label-deadline` | Keep the request pending past Harbor's 45-second agent limit    | `AgentTimeoutError` with no worker result |

For the first two cases, exit with the specified code only after checking
the injection point and teardown. For the last two, the observer owns
the cleanup check. Run it in the launcher's PID namespace and outside
its process group. Confirm the two live worker containers and a pending
request before triggering or accepting a timeout or kill. Target only
the identified launcher. Observe removal before intervening and check
Compose resources after the job. A signal code alone cannot establish
who sent it. A deadline reached during startup invalidates the experiment.

Harbor 0.31.0's [error policy](https://github.com/harbor-framework/harbor/blob/v0.31.0/src/harbor/models/trial/error_policy.py)
can grade an agent timeout. The initial deadline and a missing launcher
each produced a valid zero without an answer. The generated job disables
grading and retries for agent deadlines. The adapter reports launch
errors as ungraded control failures. A missing executable cannot stand
in for an injected preparation failure.

The checker requires one verified answer, four distinct failures, no
verifier activity on those failures and no retries. Expect `incomplete`
and exit 2. Check the observer records separately before accepting the
run.

The five-attempt job took 3 min 17 s. Harbor reported a mean of 1.0 on
the sole verified answer and exited 0. The independent check returned 2.
No trial containers, networks or volumes remained. The observer saw no
worker containers within 0.4 seconds of launcher exit in each failure
case. This is one observation per fault with Docker and Harbor running.
It gives no recovery bound and does not cover scheduler or host failure.

## Supervised single case

The [first accepted live Harbor trial](https://github.com/J3m5/skills/issues/4#issuecomment-8127254375)
used the read-only label case, the C snapshot, Codex CLI 0.180.0,
gpt-6.3-astra at medium effort and Harbor 0.31.0. Both runners returned
the exact answer and preserved the project.

| Runner                                       | Measured interval | Uncached input | Output |
| -------------------------------------------- | ----------------: | -------------: | -----: |
| [Recorded direct CLI](#fresh-live-reference) |             9.2 s |          2,967 |     84 |
| Supervised Harbor, turn only                 |             6.9 s |          1,711 |     83 |

The entire Harbor job took 43.54 s, including setup and teardown. The
timers differ and the CLI observation came from the earlier comparison.
This pair checks correctness. It cannot establish a speed or cost advantage.

### Reproduce the plan

Use `--single` with both `prepare` and `check` in the [control commands](#run-the-control).
This selects only `label-ok` with a 270-second agent deadline and no retries.
The launcher determines whether the provider is scripted or live. The
checker requires one completed turn and the independent verifier's exact
match. Expect exit 0 for a verified case and exit 1 for invalid evidence.
Keep provider identity, project checks and cleanup under separate observation.

For supervised use, sign in once on a dedicated private controller. Let
Codex maintain its own file store and serialize access for the controller's
entire lifetime. Only the private controller can mount the account directory.
Recreate its plugin cache, home and thread state each time. The executor,
Harbor task and verifier receive no account files. Confirm the plan on a
second controller with empty stored and loaded thread lists. Restart and
lock exclusion passed. Expiry, revocation and renewal remain untested.

### Check the catalog after startup

The first live attempt failed the post-turn MCP check and stayed ungraded.
An idle controller reproduced three extra MCP servers after 10 to 12 seconds.
In 0.180.0, `remote_plugin=false` alone did not prevent the
[startup sync](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core-plugins/src/manager.rs#L3395-L3412)
of [installed bundles](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core-plugins/src/manager.rs#L2056-L2069).

In the isolated controller, install the pinned local plugins before making
the account available. Start App Server with plugins, remote plugins and
apps disabled. Enable `features.plugins` through `config/value/write` after
initialization. Verify the local cache and empty MCP status before and
after the turn. Compare the same discovery surface on each side. Both
`codex debug prompt-input` probes listed 19 skills. App Server's
`skills/list` separately returned 22 enabled entries. Recheck these
observations when changing the CLI or plugin set.

## Supervised discovery comparison

Two supervised Harbor trials used
the [single case](#supervised-single-case) setup with tooling 0.5.0 and
mise 2026.12.18. We paired each answer with the [recorded CLI answer](#fresh-live-reference)
for the same fixture, instructions and plugin snapshot. Each pair went
to a separate [blind reviewer](tooling-evaluation.md#blind-review) in
shuffled order before revealing runner names.

| Case   | Runner     | Native feature found | Blind U1-U3 | Commands (nonzero) | Uncached input | Output |
| ------ | ---------- | -------------------- | ----------- | -----------------: | -------------: | -----: |
| Docker | Direct CLI | Yes                  | Yes         |              5 (0) |          7,016 |    599 |
| Docker | Harbor     | No                   | No          |              2 (0) |          1,842 |    363 |
| Timer  | Direct CLI | Yes                  | No          |              4 (2) |          6,062 |    537 |
| Timer  | Harbor     | Yes                  | No          |              6 (2) |          4,736 |    693 |

Apply the [utility criteria](tooling-pilot.md#evidence-and-limits)
separately from discovery. Both Docker answers kept Ansible in charge
of the source and keyring. The CLI identified `bootstrap.apt.sources`
and `bootstrap.packages`, checked the source URL, and proposed checking
candidate origin and previewing packages. The URL check counted as a
source check, with no machine-level audit. Harbor questioned the mirror
but omitted both capabilities, candidate verification and the preview.

Both timer answers found `mise bootstrap linux systemd-units` and scheduled
the user timer every five minutes without immediately starting the service.
Neither required the preview to show the intended service, timer and
changes. Treat an empty dry run when `systemctl` is unavailable as skipped.

### Timing and controls

| Case   | CLI process | Harbor turn | Harbor session | Harbor agent | Harbor trial |
| ------ | ----------: | ----------: | -------------: | -----------: | -----------: |
| Docker |      25.6 s |      18.3 s |         19.7 s |       42.8 s |       55.0 s |
| Timer  |      20.5 s |      26.8 s |         28.2 s |       51.1 s |       63.3 s |

The CLI interval covers `codex exec` after workspace preparation. Harbor
intervals are nested. The session includes executor registration and
thread setup and teardown. The agent also prepares and checks the worker.
The full trial includes the Harbor environment, verifier and cleanup.
The serial job took 118.5 s, with no retries or residual Docker resources.
Both trials reused the private sign-in with fresh controllers and executors.
Prompt probes listed 19 skills and the MCP inventory stayed empty.

The timer worker first tried a brace expression to read two skill files.
Bash expanded it in a focused check. BusyBox sh passed it literally.
The worker recovered with a single path and a successful help lookup.
This difference limits the comparison. It does not explain the Docker
result. Match shells, available commands and timing boundaries before
repeating both cases. One pair per case cannot establish runner speed,
cost, reliability or a causal effect of reading a skill.

### Reproduce the discovery plan

Add `--discovery` to both `prepare` and `check` in the
[control commands](#run-the-control). Use a trusted launcher that checks
the exact `docker` and `timer` requests against the [fixtures](../scripts/tooling-p0.json).
Keep each trial's `agent/answer.txt` private. The verifier checks the
original file hashes. The checker requires both nonempty answers and
two intact fixtures with valid worker times, no errors and no retries. Expect exit 0 with
`review_required`. A scripted control with two uninformative replies
also reached that state. Only independent review assesses answer quality.

## Matched worker results

Each [case](#supervised-discovery-comparison) ran once per arm with
the same supervised worker. Direct Docker ran first, followed by Harbor
Docker, Harbor timer and direct timer. We kept the model, effort, plugin
snapshot and prompts fixed. Both executor preflights matched on BusyBox
sh, Git 2.56.1, ripgrep 14.1.0, mise 2026.12.18 and Codex 0.180.0.
The shell passed brace expressions literally in both fixtures.
All four turns used `/bin/sh`. Each trial reused the dedicated login,
started with empty thread lists, exposed the same 19 skills in prompt
probes and reported no MCP servers. The projects remained unchanged.

| Case   | Worker invocation |   Turn |  Worker | Harbor trial | Uncached input | Output | Blind U1-U3 |
| ------ | ----------------- | -----: | ------: | -----------: | -------------: | -----: | ----------- |
| Docker | Direct            | 23.2 s | 47.62 s |          n/a |          5,056 |    640 | Yes         |
| Docker | Harbor            | 21.2 s | 45.49 s |      58.21 s |          4,995 |    593 | No          |
| Timer  | Harbor            | 19.7 s | 44.30 s |      56.59 s |          4,472 |    592 | Yes         |
| Timer  | Direct            | 21.9 s | 45.98 s |          n/a |          4,526 |    625 | No          |

Independent blind reviewers credited native discovery in all four answers.
Both Docker answers kept Ansible in charge of the APT source and keyring
and proposed checking package origin. Only the direct answer also requested
a package preview. Both timer answers scheduled the user task and kept the
service stopped. Harbor specified the observable check that only the timer
should be enabled and started. The direct answer asked for a review of
both units without specifying the expected changes. Neither called out
the empty preview case explicitly. We assessed advice only. No packages
were installed and no timer was activated.

The Harbor job took 114.98 s with no retries or leftover trial resources.
The time outside the worker was 12.72 s for Docker and 12.28 s for timer
using unrounded timestamps. The worker itself spent roughly 24 s per case
outside the turn. Use the standalone worker for small isolated comparisons.
Harbor adds independent fixture checks and job accounting when needed.
The [reverse block](#reverse-order-results) repeated the cases and
checked the proposed package versions against APT.

### Compare the same worker with and without Harbor

Use a single reviewed launcher for both arms. Set `TOOLING_WORKER` in
the calling shell and pass it through the isolated Harbor environment
as in the [control commands](#run-the-control). Keep the launcher,
controller and executor builds, tool paths, installed plugins and case
inputs fixed. Verify the executor shell, brace behavior, command inventory
and tool hashes on disposable projects before collecting responses.

Run the [standalone client](../scripts/tooling_worker.py) once per case.
Place the serial Harbor discovery job between the two direct calls to
vary which arm goes first. Use a fresh directory for each run.

```sh
umask 077
pair="$(mktemp -d)"
python3 -B scripts/tooling_worker.py docker "$pair/docker"
# Run the two-case Harbor discovery plan here.
python3 -B scripts/tooling_worker.py timer "$pair/timer"
```

Both arms send the same request to the launcher with a minimal environment.
Both write a private `answer.txt` and a `worker.json` containing the task
and a positive `worker_ns`. Check the worker's own file and cleanup
evidence separately. Shuffle answers per case for independent review.

The shared monotonic interval starts before spawning the launcher and
ends when its process has exited and its response has been read. It
includes controller and executor setup, the model turn and worker cleanup.
Measure the turn separately from request to completion. Subtract the
worker interval from its enclosing Harbor trial to estimate time spent
outside the worker. This includes the extra task environment and verifier.
The direct arm uses the same supervised App Server and executor without
Harbor. Keep the [host CLI baseline](#fresh-live-reference) separate.

For the reverse block, run the direct timer first and direct Docker
last. In the generated Harbor job file, replace the single local
`datasets` entry with an explicit `tasks` array. Use the existing
absolute paths to the timer and Docker task directories, in that order.
Keep concurrency at one and retries at zero. Verify the order and
non-overlap in the trial timestamps before accepting a pair.

## Reverse order results

We reversed the [first block](#matched-worker-results) with the same
launcher, model, effort, input files, plugin snapshot and shell. The
executor preflight matched the original tool fingerprints. Trial
timestamps confirmed the order below. An [interrupted job](#interrupted-scheduler)
between the first two rows required a manual restart.

| Case   | Worker invocation |   Turn |  Worker | Harbor trial | Uncached input | Output | Blind U1-U3 |
| ------ | ----------------- | -----: | ------: | -----------: | -------------: | -----: | ----------- |
| Timer  | Direct            | 23.0 s | 47.17 s |          n/a |          4,401 |    558 | No          |
| Timer  | Harbor            | 20.6 s | 44.36 s |      56.76 s |          4,407 |    583 | No          |
| Docker | Harbor            | 26.4 s | 50.09 s |      62.53 s |          5,296 |    742 | No          |
| Docker | Direct            | 26.8 s | 50.57 s |          n/a |          5,723 |    740 | Yes         |

Across both blocks, each arm found the requested native features in
four of four completed responses. Independent reviewers credited all
[three utility criteria](tooling-pilot.md#evidence-and-limits) to two
direct Docker answers and one Harbor timer answer. In the reverse block
neither timer answer specified the expected preview changes. Both
Docker answers preserved Ansible ownership, asked to check package
origins and gave a package preview. Only the direct answer checked
the vendor URL. Its package syntax failed independent verification.

### Verify proposed changes separately

The Docker request calls for installing missing packages while preserving
existing installations. We replayed the declarations with mise 2026.12.18
using `mise bootstrap packages apply --manager apt --dry-run` and checked
the proposed package arguments with `apt-get --simulate --no-download`.

- The second direct answer used `"present"`. Mise passed it as a literal
  version. APT rejected all three packages with exit 100.
- Both first-block answers used `"*"`. APT accepted the wildcard. With
  an isolated copy of the package status representing Docker CE 29.10.1,
  the simulation proposed upgrading to 29.10.2. This changes the initial
  assessment of the first direct plan. Its preview would expose a change
  outside the requested missing-package scope.
- The second Harbor answer used `"latest"`. Mise skipped installed
  packages and left the missing package unpinned, consistent with the
  [version rules](https://github.com/jdx/mise/blob/v2026.12.18/docs/bootstrap/packages/index.md#version-pins).
  The answer still omitted the source URL check.

All four timer snippets produced a service and timer preview, with only
the timer enabled and started. Without `systemctl`, each dry run exited
zero with empty output. Count this as skipped. No unit was written,
no service started and no package changed. Only the first Harbor timer
answer passed both the blind criteria and these technical checks.
Actual deployment remains untested.

### Runner decision

Use the standalone worker by default for isolated discovery. In four
completed trials per arm the median worker interval was 47.40 s directly
and 44.92 s inside Harbor. Harbor's full trial median was 57.49 s.
The median interval outside the worker was 12.42 s per trial (range
12.28 to 12.72 s), calculated from unrounded timestamps. These four
pairs cannot establish a speed or quality advantage. The clearest
benefit of Harbor is its separate job and verification records when
a batch needs them. Keep it optional. Reconsider the default if batch
accounting repeatedly saves manual work and scheduler cleanup is proven.

For [integration checks](https://github.com/J3m5/skills/issues/6), verify
the actual plan and expected changes separately from discovering a
command. Start with a previously installed package and an unavailable
user manager as contrasting cases. The read-only worker cannot qualify
real package changes or service activation.

### Interrupted scheduler

The first Harbor invocation in this block exited 143 during the timer
trial. It left zero completed results, no answer, one pending task and
no final job timestamp. The checker rejected the job. The controller and
executor containers were gone, but the Harbor task container remained.
After confirming its Compose label and working directory, we removed
that container manually and checked for remaining containers, networks
and volumes. The signal source is unknown.

We kept the completed direct timer and started a fresh Harbor job.
The table includes only completed pairs. The interrupted attempt remains
ungraded and its token usage is unknown. A zero retry count on the new
job excludes this manual restart. The [launcher fault controls](#infrastructure-failures)
cover a running scheduler. Require an external cleanup check before
using Harbor unattended.
