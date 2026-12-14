---
name: mise
description: Configure or diagnose mise tool selection, project environments, tasks, daemons and agent skill distribution.
metadata:
  required_tools:
    - mise
---

# mise

A tool being installed, selected by mise, and reached by the caller are
separate facts. Compare `mise config ls`, `mise which <executable>` and the
caller's actual executable in the affected directory. A working shell can
hide an IDE, Git hook or agent using another environment.

Match changes to the owning config and the project's pinned versions. The
references cover mise 2026.12.6. For version-sensitive options, check the
installed subcommand's help.

- [Configuration](references/configuration.md), [environments](references/environments.md)
  and [trust](references/trust.md) for scope, overrides and side effects.
- [Toolchains](references/toolchains.md) and [lockfiles](references/lockfiles.md)
  for installation, upgrades and reproducibility.
- [Tasks](references/tasks.md), [results](references/task-results.md)
  and [caching](references/caching.md) for selection and execution evidence.
- [Daemons](references/daemons.md) for readiness, ownership and worktrees.
- [Agents](references/agent-integration.md) for skills, non-interactive shells and MCP.
