---
name: gitlab-ci-skill
description: >-
  Create, change or troubleshoot GitLab CI/CD pipelines, including job selection,
  reusable components, failed jobs and pipeline performance.
---

# GitLab CI

Work in the checkout that owns the pipeline. Identify the entry file and
the event that should trigger the affected jobs. For a new pipeline, start
from the build and test commands the project already uses.

Check the configuration with `glci lint` before using `glci show` to inspect
the graph for the intended event. An invalid stage can produce a successful
but empty graph. A graph alone cannot establish that jobs passed.

- [Validation](references/validation.md) covers local checks, server-side
  validation, simulations and actual execution.
- [Components](references/components.md) covers includes, inputs and name collisions.
- [Debugging](references/debugging.md) distinguishes missing pipelines,
  skipped jobs and runner failures.
- [Optimization](references/optimization.md) covers dependencies, caches and artifacts.

Report what was checked, the event and any unresolved dependency that
limits the result. For merge requests and other GitLab operations, use
the project’s GitLab CLI skill when available.
