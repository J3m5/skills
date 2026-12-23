---
name: arbitre
description: Lint and fix GitHub Actions, check pinned actions for updates, run existing CI locally before push with Arbitre, or diagnose skipped jobs, hk SARIF reports and jactionlint migrations.
metadata:
  required_tools:
    - arbitre
---

# Arbitre

Trace the existing workflow into the scripts it calls before adding a
second workflow or a wrapper. Check the project's active tasks and policy.
Keep reviews read-only.

Check `arbitre --version` and, for local execution, `arbitre run --version`.
Examples use Arbitre 3.0.0 or 3.1.0, runner behavior 1. Prefer the pinned
binary's help when flags differ. In a mise project compare `mise which arbitre`
with the actual hook or runner environment. Use the existing task when it
covers the request.

- [Action freshness](references/lint.md#updates-and-v3-migration) for
  checking pinned releases before querying GitHub by hand. Keep network
  checks out of offline hooks.
- [Lint and repair](references/lint.md) for rule selection, config, migration,
  baselines and safe fixes. Start with `arbitre` at the root
  or `arbitre --format json -- .github/workflows/ci.yml` for one file.
- [Local execution](references/run.md) for events, matrix selection, trust,
  sandbox checks and network access. A skipped job can exit zero. Start with
  `arbitre run --list --json ci` for a workflow named ci.yml.
- [Git hooks and CI reuse](references/integration.md) for staged content,
  SARIF, mise tasks and pre-push checks. Check `hk builtins` before writing
  Pkl. Consult hk or mise for launcher or task mechanics.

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
