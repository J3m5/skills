---
name: mise
description: Diagnose or design machine provisioning, development environments and project orchestration with mise. Find native alternatives to custom scripts and trace skipped tasks or tool resolution issues.
metadata:
  required_tools:
    - mise
---

# mise integration

Confirm the target host and checkout. Trace the caller through trust,
active configuration, imports and existing tasks. Reuse working entry
points. Keep one owner per resource until a replacement is verified.

Distinguish machine tools from the project toolchain. Keep application
dependencies with the project's package manager and lockfile, and domain
logic in project code.

For version-sensitive choices, check the target's `mise --version` and
matching manual. Use nested help or the relevant [schema](https://mise.jdx.dev/schema/mise.json)
when needed. The online schema can be newer. Top-level help misses
declarative features.

Before adding a script, wrapper or provisioning role, explain the gap in
native support. For consequential choices, try the native route and a
contrasting case in isolation. If a probe is unavailable, state what
remains unverified.

For persistent changes, verify the result after a second run, including
skipped steps, local edits and recovery.

## Find the native route

- Prepare a workstation or fleet with [bootstrap](../mise-bootstrap/SKILL.md).
  Check machine modules, remote inventory, Git clones and settings, SSH,
  APT sources, packages, Docker Engine, services and Compose separately.
- Trace checks across tools with [development environments](../dev-environment/SKILL.md).
  See [hk](../hk/SKILL.md) for Git hooks and [Arbitre](../arbitre/SKILL.md)
  for GitHub Actions checks and local CI.
- Deploy files, render Tera or preserve local edits with
  [dotfiles and managed blocks](references/dotfiles.md).
- [Start a project or share checks](../mise-scaffolding/SKILL.md). Try a scaffold
  task with Usage, config includes, remote task catalogs or task templates.
- [Find a tool](references/toolchains.md) with search and the registry.
  Compare backends, `[tools]`, package manager `[deps]` and
  [native locks](references/lockfiles.md).
- Preview project dependency updates with [mise deps upgrade](references/lockfiles.md#project-dependency-updates).
  For a Nix development shell, check [flake selection](references/environments.md#flake-selection).
- Resolve [configuration](references/configuration.md), profiles, saved
  variables, [environment](references/environments.md) and
  [trust](references/trust.md). Check `mise config ls`, `mise which` and
  the executable actually reached by the shell, hook or agent.
- Discover [tasks](references/tasks.md), tags and aliases. Expose parameters
  with [Usage](references/usage.md). For committed files with local edits,
  check [mise run --at](references/tasks.md#check-a-git-revision).
- Distinguish skipped, restored and executed checks using
  [task reports](references/task-results.md) and [cache inputs](references/caching.md).
- Schedule recurring jobs with [systemd timers](references/systemd.md).
  For live processes inspect [daemons](references/daemons.md) and
  [Pitchfork](references/pitchfork.md).
- Diagnose setup with [status, doctor and skills](references/agent-integration.md).
  Verify which guide the agent actually sees and which version supplied it.

Inspect inputs before execution. Even a plan can render executable templates,
a remote preview can upload files and a package command can install tools.
Even `pnpm exec` can install missing dependencies offline. Use static
evidence for read-only audits. For authorized probes, check the resolved
runtime directly.
