---
name: dev-environment
description: Set up a complete development environment from scratch, onboard developers and agents, or redesign how setup, hooks, local CI and services work together. For a targeted diagnosis or configuration change, go directly to the relevant specialist even if other tools appear.
---

# Development environment

Inspect the project's instructions and existing entry points. Trace what a
fresh checkout needs to reach its first successful change without a personal
shell profile. Preserve public commands and avoid implicit installs during
audits. Keep the setup as small as the request allows.

Give each check one owner. Reuse the project's commands across local tasks,
Git and CI where their inputs agree. Load only the guide for the next
unresolved decision from the active catalog or consult pinned CLI help.

- Setup, dependencies and task inputs use mise.
- Staged content and hook installation use hk.
- Workflow lint and local job execution use Arbitre.
- For overlapping checks or cache reuse consult [validation](references/validation.md).
- For shared state or multiple instances consult [service isolation](references/services.md).

Check tool resolution with an empty data directory before trusting a warm
installation. Preserve explicit backends for tools missing from the registry.

Verify the documented path from a clean non-interactive shell. Introduce a
controlled failure in a disposable copy, confirm the intended check rejects
it and retry after repair. Report what actually ran and any hosted checks
still outstanding. Keep audits read-only.
