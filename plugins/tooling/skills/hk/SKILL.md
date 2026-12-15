---
name: hk
description: Resolve hk hook installation, partial commits, recovery, Pkl compatibility, CI and interactions between steps or workspaces.
metadata:
  required_tools:
    - hk
    - git
---

# hk integration

The official `hk-configure` and `hk-debug` skills cover routine setup and
diagnosis when available in the agent catalog. This guide covers integration
details through hk 2.16.0 and Git 2.56.

For an unfamiliar project, identify the installed launcher, hk version
and selected config. Check `HK_FILE` and local Pkl overrides. Compare
`hk validate --json` with a plan for the original hook and file scope,
such as `hk run pre-commit --plan --why NAME`. A check on all files
cannot reproduce a partial commit by itself.

- [Hooks and staging](references/hooks-and-staging.md) for Git launchers, index contents and recovery.
- [Advanced steps](references/advanced-steps.md) for selection, concurrency, caching and tests.
- [Compatibility](references/compatibility.md) for imports, overlays and migrations.
- [CI and agents](references/ci-and-agents.md) for reports, effects and host integration.
