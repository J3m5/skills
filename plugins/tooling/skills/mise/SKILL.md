---
name: mise
description: Find native mise options before scripting tasks, dotfiles or tool installation. Diagnose dependencies, trust, scheduled checks, shared environments and agent integration. Route machine setup and project generation to the focused guides.
metadata:
  required_tools:
    - mise
---

# mise integration

Before choosing a wrapper, generator or provisioning role, find the row
for the user's goal. Inspect the active configuration, imports, existing
tasks and their actual caller. Keep the current owner until a replacement
has been verified. Revisit this choice when moving from research to code.

Check the target's `mise --version`, its bundled manual or the matching
release, nested help and the relevant [schema](https://mise.jdx.dev/schema/mise.json)
section. The online schema can be newer. Top-level help misses declarative
features. For a consequential choice, try the native route in a disposable
fixture and test a contrasting case. State the specific gap that remains
before adding custom code. If a probe is unavailable, say what is unverified.

## Find the native route

- Prepare a workstation or fleet with [bootstrap](../mise-bootstrap/SKILL.md).
  Check machine modules, remote inventory, Git clones and settings, SSH,
  APT sources, packages, Docker Engine, services and Compose separately.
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
