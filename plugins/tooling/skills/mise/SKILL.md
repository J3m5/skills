---
name: mise
description: Resolve mise integration issues across shell, IDE, hooks and agents, including task caches, Usage arguments, Pitchfork services, worktrees and skill discovery.
metadata:
  required_tools:
    - mise
---

# mise integration

Use the official `mise` skill and bundled documentation when available for
ordinary configuration. Use this guide when callers or tools disagree. Read
only the relevant reference. If a guide is absent, use the installed CLI's
help and the project's existing conventions.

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
- [Usage and File Tasks](references/usage.md) for parsing, help and refusal tests.
- [Daemons](references/daemons.md) for readiness, ownership and worktrees.
- [Pitchfork integration](references/pitchfork.md) for restart decisions, service isolation and recovery.
- [Agents](references/agent-integration.md) for skills, non-interactive shells and MCP.
