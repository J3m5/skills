# Runner qualification

[Issue #4](https://github.com/J3m5/skills/issues/4) is testing whether
runners preserve [the discovery experiment](tooling-evaluation.md).
Keep Codex CLI 0.180.0 as the reference for now. It loads the real plugin
and exposes the project catalog. Harbor is a candidate for isolated
verification. The default probe in plugin-eval needs explicit setup
before any comparison of model behavior.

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

For the timer, a plausible answer is a separate observation from a
working preview. Use an unavailable user manager as a failure control.
Record a skipped service as unverified, even on exit 0. A lexical check
can exercise the verifier wiring. It cannot prove a real timer would fire.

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

## Remaining work

Run the same independently verified correction through each runner after
qualifying its catalog and isolation. Include a live comparison only where
credentials can stay outside the task boundary. Track elapsed time, cost
and maintenance separately from model output. A runner that cannot preserve
the same plugin names or clean initial state is testing a different condition.
