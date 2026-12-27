# Tooling evaluation roadmap

The user should get a working native solution without having to name the
feature or correct an unnecessary implementation. Measure the result and
how the agent got there. A visible guide, a successful read and a correct
decision are separate observations.

## P0. Measure discovery

[Discovery study #3](https://github.com/J3m5/skills/issues/3) starts with
the [six cases](scripts/tooling-p0.json) and the [protocol](docs/tooling-evaluation.md).
The [first pass](docs/tooling-pilot.md) covered 48 fresh Codex sessions.
The [40 follow-up trials](docs/tooling-replication.md) covered Docker,
timers and nearby text lookups. Keep the existing
offline checks for packaging, examples, hooks and privacy. Live model
runs are opt-in. Repeat close calls before changing prompts or defaults.

Keep focused entry points for machine setup and project creation while
testing the official guide alongside them. Prefer the installed manual
for syntax. Keep ownership, cross-tool decisions and failure cases here.
Check whether descriptions help more than additional skill names.

## P1. Qualify the environment and upstream integration

- [Runner comparison #4](https://github.com/J3m5/skills/issues/4) keeps
  Codex CLI as the live reference. [Harbor with preinstalled plugins](docs/tooling-runners.md#preinstalled-harbor-experiment)
  matched the catalog and project reads. The [lifecycle controls](docs/tooling-runners.md#authentication-and-cleanup)
  exposed incomplete cleanup after preparation errors. The separate
  [supervised worker](docs/tooling-runners.md#supervised-worker-qualification)
  passed interruption and recovery controls. The [mixed Harbor job](docs/tooling-runners.md#mixed-harbor-job)
  detects an ungraded interruption despite a perfect reported mean.
  [Four infrastructure failures](docs/tooling-runners.md#infrastructure-failures)
  stayed ungraded and left no trial resources. The [supervised label case](docs/tooling-runners.md#supervised-single-case)
  matched the direct CLI after isolating plugin startup. In the
  [discovery comparison](docs/tooling-runners.md#supervised-discovery-comparison),
  Harbor missed native APT features. Both runners missed the timer
  preview criterion. The [matched repeat](docs/tooling-runners.md#matched-worker-results)
  found native features in all four answers. Each arm missed one
  preview criterion. Keep the host CLI as the original reference and
  use the standalone worker for small isolated comparisons. Use Harbor
  when a batch needs independent verification and accounting. Reverse
  the order for further comparisons. Keep live runs out of automated checks.
- [Official integrations #5](https://github.com/J3m5/skills/issues/5)
  [tracks plugin changes](docs/tooling-maintenance.md#official-mise-integrations)
  on main and in releases. Review candidate revisions separately. Use P0 to
  decide whether to adopt a released guide or remove overlapping text.
  Recheck names, trust and activation before recommending a change.
  Keep MCP optional and scoped to the project.

## P2. Verify real changes and regressions

[Integration suite #6](https://github.com/J3m5/skills/issues/6) depends
on the runner comparison and discovery baseline. Exercise fresh and
warm projects, staged changes and real failure recovery across mise, hk,
Arbitre, Usage and Pitchfork. Use containers for project checks and
disposable machines for login sessions, package sources and services.
Report paired regressions, runtime, usage and incomplete trials. Only
adopt a release gate after measuring repeatability and cost.
