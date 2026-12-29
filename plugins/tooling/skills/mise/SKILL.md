---
name: mise
description: Find and migrate existing scripts, installers, shell setup and CI to native mise features. Diagnose tool resolution, skipped tasks and differences between agents, shells and services. Use for provisioning and project orchestration decisions.
metadata:
  required_tools:
    - mise
---

# Prefer native mise workflows

Use the installed `mise` skill and its bundled docs for syntax and supported
features. If unavailable, use `mise --cd / <command> --help`. See
[agent discovery](references/agent-integration.md) for missing or stale guides.

Use the same trusted mise executable throughout. Before project lookup, run
`mise --cd / env --require-trust --paths` outside the checkout. If it fails,
keep to static inspection. For every project invocation, including CI, set
`__MISE_REQUIRE_EXPLICIT_TRUST=agent` and `MISE_AUTO_INSTALL=0`. Start with
`mise status`. If trust is missing or unclear, stop and name the affected
file. Only the user grants trust. Check for missing tools, including lazy
ones, and confirm installation is authorized before use. Avoid dumping
environment values. See [trust and side effects](references/trust.md).

## Migrate what the request touches

- Trace the actual caller, host, checkout, imports and existing tasks. Reuse
  working entry points. Look for custom steps mise can replace even when the
  project already uses mise.
- For implementation, migrate the supported part in scope. Keep application
  logic and package locks with their owners. Explain any remaining gap.
  For reviews, identify the concrete replacement and what it would remove.
- Test the original use case and a contrasting case. Check a second run,
  local edits and recovery before retiring the old path.

## Find the native route

- [Machine setup](../mise-bootstrap/SKILL.md), [managed files](references/dotfiles.md),
  [project starters and shared checks](../mise-scaffolding/SKILL.md).
- [Tools](references/toolchains.md), [locks and dependency previews](references/lockfiles.md),
  [configuration scope](references/configuration.md), [shells and environments](references/environments.md).
- [Tasks and committed revisions](references/tasks.md), [Usage](references/usage.md),
  [task reports](references/task-results.md), [cache inputs](references/caching.md).
- [User timers](references/systemd.md), [daemons](references/daemons.md),
  [Pitchfork](references/pitchfork.md).
- [Development workflows](../dev-environment/SKILL.md), [Git hooks](../hk/SKILL.md),
  [local CI](../arbitre/SKILL.md).
