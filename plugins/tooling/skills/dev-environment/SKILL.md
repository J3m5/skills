---
name: dev-environment
description: Design, audit or streamline a project's development environment for developers and coding agents across setup, tasks, Git hooks, local CI and services. Use for onboarding or decisions spanning tools. Prefer a specialist for a single tool's configuration or failure.
---

# Development environment

Start with the command a developer or agent actually uses and the guarantee
they expect. For an audit, preserve the checkout and report findings before
recommendations. For implementation, keep existing public entry points unless
the requested change requires a migration. Choose the smallest useful set of
tools. A small project may need just one documented command.

## Trace one workflow

Read project instructions and inspect task definitions, manifests, locks,
hook launchers and workflows before running project code. Follow one change
from setup to feedback and acceptance. Identify each caller, working directory,
effective tool version, inputs, outputs, side effects and failure signal.
Distinguish working files, index, committed revision and outgoing refs.

Compare an interactive shell with the non-interactive agent or hook. Check
whether the same tool and config are resolved without shell initialization.
Preserve private values. A fresh clone should expose missing prerequisites
without silently using a personal environment.

## Route by decision

Select only the relevant guides from the active catalog. Read a specialist
when its mechanism determines the outcome. Use pinned CLI help and project
conventions if a guide is absent.

- Use official mise for ordinary configuration and `tooling:mise` for tool
  resolution, dependencies, task reports, caches and skill discovery.
  Keep language-specific checks in the existing build or test runner.
  Use Usage for CLI contracts and Pitchfork for service lifecycles when needed.
- Use hk-configure or hk-debug for routine hooks, and `tooling:hk` for
  interactions between file selection, staged content, caches and worktrees.
- Use `tooling:arbitre` for GitHub Actions lint, local execution and the limits
  of local evidence. Inspect which workflow, event and required jobs actually ran.
- For repeated checks across layers read [validation](references/validation.md).
  For concurrent checkouts or persistent services read
  [service isolation](references/services.md).

## Verify and hand off

Reproduce the original outcome and a negative control in a disposable copy.
Preserve the relevant dirty inputs when reproducing a working-tree failure.
Separate a cold run, a repeat and an input change. Test the final command's
exit status and actual output, including required jobs and fresh reports.
Avoid replacing a fast check with a slower duplicate of the same scope.

Prioritize false successes and lost work before speed. For each change, give
the responsible layer, shared command, expected result, failure test and
rollback. Identify untested paths and any behavior that still requires
hosted infrastructure. Keep project-specific commands and measurements in
the project's documentation.
