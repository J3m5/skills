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

- [Runner comparison #4](https://github.com/J3m5/skills/issues/4) starts
  from the P0 fixtures. The [first runner probes](docs/tooling-runners.md)
  retain Codex CLI as the reference. Qualify plugin-eval and Harbor
  before comparing outcomes. Require the same installed plugin, verified activation,
  real child traces and an independent failure control. Choose the
  smallest option that retains these properties.
- [Official integrations #5](https://github.com/J3m5/skills/issues/5)
  follows the upstream plugins alongside binary releases. Use P0 to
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
