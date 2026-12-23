---
name: mise
description: Configure or diagnose mise tasks, tools and environments. Schedule periodic Linux user jobs, check a Git revision with local edits, expose task flags, or resolve shell, hook, cache, Pitchfork and agent skill discovery issues.
metadata:
  required_tools:
    - mise
---

# mise integration

Before scripting, trace the active task through imported configs, shared
scripts and project wrappers. Check the project's mise version, its official
skill or bundled docs when available, nested help and the config schema. Top-level
help alone can miss declarative features.

- Schedule a recurring Linux job with [systemd timers](references/systemd.md).
  For a running service see [daemons](references/daemons.md).
- Check committed files while keeping local edits with
  [mise run --at](references/tasks.md#check-a-git-revision).
- Turn an environment-only parameter into a documented flag with
  [embedded Usage](references/usage.md).

A tool being installed, selected by mise, and reached by the caller are
separate facts. Compare `mise config ls`, `mise which <executable>` and the
caller's actual executable in the affected directory. A working shell can
hide an IDE, Git hook or agent using another environment.

Match changes to the owning config and the project's pinned versions. The
integration baseline is mise 2026.12.10. Check `mise --help` before using
commands from a newer guide. For example, 2026.12.12 lists `status`, while
2026.12.10 can interpret that name as a project task.

For read-only probes, inspect manifests before invoking package scripts.
Even `pnpm exec` can install missing dependencies offline. Use the resolved
runtime directly. For workspace changes check [installation inputs](references/caching.md).

- [Configuration](references/configuration.md), [environments](references/environments.md)
  and [trust](references/trust.md) for scope, overrides and side effects.
- [Toolchains](references/toolchains.md) and [lockfiles](references/lockfiles.md)
  for installation, upgrades and reproducibility.
- [Tasks](references/tasks.md), [results](references/task-results.md)
  and [caching](references/caching.md) for selection and execution evidence.
- [Pitchfork integration](references/pitchfork.md) for restart decisions, service isolation and recovery.
- [Agents](references/agent-integration.md) for skills, non-interactive shells and MCP.
