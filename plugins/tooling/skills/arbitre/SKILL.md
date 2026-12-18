---
name: arbitre
description: Lint, fix and rehearse GitHub Actions workflows locally with Arbitre, migrate jactionlint, interpret skipped jobs, and integrate SARIF and revision checks with hk and mise.
metadata:
  required_tools:
    - arbitre
---

# Arbitre

Start with the requested outcome. Linting, planning and executing a workflow
provide different evidence. Inspect the project's existing commands, workflow
and config before choosing a path. Keep a request for review read-only.

Check `arbitre --version` and, for local execution, `arbitre run --version`.
The examples target Arbitre 3.0.0, runner behavior 1. Prefer the pinned
binary's help when flags differ. In a mise project compare `mise which arbitre`
with the actual hook or runner environment. Use the existing task when it
covers the request.

- [Lint and repair](references/lint.md) for rule selection, config, migration,
  baselines, safe fixes and action updates. Start with `arbitre` at the root
  or `arbitre --format json -- .github/workflows/ci.yml` for one file.
- [Local execution](references/run.md) for events, matrix selection, trust,
  sandbox checks, network, caches and hosted-runner differences. Start with
  `arbitre run --list --json ci` for a workflow named ci.yml.
- [Git hooks and CI reuse](references/integration.md) for staged content,
  SARIF, mise tasks, pre-push checks and regression probes. Consult the
  companion hk or mise skill for the underlying launcher or task mechanics.

For fresh mise setups, inspect `mise tool arbitre` with an empty temporary
`MISE_DATA_DIR` and auto-install disabled. A cached binary can hide a missing
registry entry. If needed, set `backend = "packslip:github.com/jdx/arbitre"`
under `[tool_alias.arbitre]` for a compatible mise version and recheck.

For a commit-only failure, compare the index with the working file using
the [hook probe](references/integration.md). Verify the failing SARIF rule
and distinguish it from a launcher or stash failure.

Before running steps, review code and dependencies, possible writes, network
access and publication effects. Keep credentials and deployment jobs out of
local trials. Stop if the intended sandbox fails its probe. Use a disposable
trusted fixture to diagnose the failure.

After editing a workflow, compare full lint before and after the edit, then
replay each event in scope. A successful local run can coexist with a new
lint error. Preserve requested trigger coverage and permissions. Treat a
policy conflict as unresolved until the project supplies a decision.

Report the files or revision, event and required jobs actually covered.
Distinguish failures, skipped work and remaining hosted checks. Include the
smallest reproducible command and redact sensitive output.
