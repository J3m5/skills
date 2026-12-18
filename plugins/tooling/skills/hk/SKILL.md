---
name: hk
description: Resolve hk integration failures involving partial commits, hook launchers, worktrees, Git environment leaks, Pkl schemas, step caches or CI reports.
metadata:
  required_tools:
    - hk
    - git
---

# hk integration

The official `hk-configure` and `hk-debug` skills cover routine setup and
diagnosis when available in the agent catalog. For cross-tool failures,
use the relevant reference below. Check the installed help and selected Pkl
schema when upstream guidance differs. The baseline is hk 2.17.0. Git hook
installation depends on the caller's Git version.

For an unfamiliar project, identify the installed launcher, hk version
and selected config. Check `HK_FILE` and local Pkl overrides. Compare
`hk validate --json` with a plan for the original hook and file scope,
such as `hk run pre-commit --plan --why NAME --json`. A check on all files
cannot reproduce a partial commit by itself.

For partially staged workflows, check the stash strategy and the actual
SARIF diagnostic together. Follow the [Arbitre integration guide](../arbitre/references/integration.md)
when that linter owns the step.

- [Hooks and staging](references/hooks-and-staging.md) for launchers, index contents, nested repositories and recovery.
- [Advanced steps](references/advanced-steps.md) for selection, concurrency, caching and tests.
- [Compatibility](references/compatibility.md) for imports, overlays and migrations.
- [CI and agents](references/ci-and-agents.md) for reports, effects and host integration.
