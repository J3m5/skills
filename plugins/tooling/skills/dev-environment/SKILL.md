---
name: dev-environment
description: Rebuild a development machine, create a starter or simplify onboarding across tools, shared tasks, hooks, services and local CI. Trace missing or duplicate checks between layers. Route single-tool changes directly to the specialist.
---

# Development environment

Start with one user-visible outcome, such as rejecting a broken outgoing
commit. Follow the existing entry point through imports, shared scripts
and workflow steps. Preserve public commands. Keep audits read-only
and avoid implicit installs.

Before adding a wrapper, check what the selected tools can already do.
Consult only the relevant installed guide, nested help or schema. Try the
smallest native path in a disposable project and identify the remaining
gap. Carry this decision into implementation.
For each resource, keep the current owner, candidate and verified gap in
the working plan. Recheck that choice before adding another implementation.
Give each check one owner and reuse it where the inputs agree.

- Before writing a provisioning role, checkout loop or installer, check
  [mise bootstrap](../mise-bootstrap/SKILL.md) for repositories,
  machine profiles, package sources and services. Compare the existing
  owner with a reviewed plan. Keep an existing manager on overlap.
- For a project template or shared checks, compare [native recipes](../mise-scaffolding/SKILL.md),
  task imports and targeted edits before creating a generator.
- For scheduling, parameters, locks, diagnostics and revision checks,
  start with the [mise capability map](../mise/SKILL.md).
- For staged checks or multiple outgoing refs, consult hk.
- For workflow lint, action updates or local job execution, consult Arbitre.
- For overlapping checks or cache reuse consult [validation](references/validation.md).
- For shared state or multiple instances consult [service isolation](references/services.md).

For a fresh checkout, check tool resolution with an empty data directory
before trusting a warm installation. Preserve explicit backends for tools missing from the registry.

Verify the documented path from a clean non-interactive shell. Introduce a
controlled failure in a disposable copy, confirm the intended check rejects
it and retry after repair. Report what actually ran and any hosted checks
still outstanding.
