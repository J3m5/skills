---
name: hk
description: Integrate checks and optional fixes into Git hooks with hk, validate outgoing branches before push, or debug partial commits, launchers, worktrees, Pkl schemas, step caches and CI reports.
metadata:
  required_tools:
    - hk
    - git
---

# hk integration

Consult the official `hk-configure` or `hk-debug` skill when available.
Before writing Pkl commands, run `hk builtins` and check the builtin
against the project's loaded schema and existing overrides. A pinned
package can differ from the installed binary. Reuse matching steps and
customize only the uncovered behavior.

Before scripting hook installation, inspect the existing launcher and
`hk install --mise`. For outgoing branches, follow the
[pre-push input](references/hooks-and-staging.md#validate-outgoing-commits)
through the launcher. Examples use hk 2.17.0 unless marked otherwise.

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
