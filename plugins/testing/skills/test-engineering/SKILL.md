---
name: test-engineering
description: >-
  Design behavioral and regression tests, diagnose flaky tests, or audit
  assertions and test doubles. Covers Vitest and Playwright Test suite
  design, fixtures, account isolation and worker concurrency.
---

# Test engineering

Identify a plausible defect and the observable outcome that would expose it.
Derive the expectation independently of the logic at risk. Choose a boundary
that preserves the failure mechanism. A mock can reproduce an input or timing
condition, but cannot prove the real provider behaves that way.

For a regression, observe the intended failure before the fix when feasible.
If the fix is already present, use a safe comparison or state what remains
unproven. Distinguish tests collected, executed, skipped and passed. Check
runner errors as well as assertion results.

- [Design](references/test-design.md) for boundaries, doubles and asynchronous races.
- [Oracles](references/test-oracles.md) for weak assertions, counterexamples and mutation evidence.
- [Playwright Test](references/playwright.md) for shared accounts, multi-role tests,
  setup dependencies, worker retries and failures under parallel load.
- [Vitest](references/vitest.md) for runner-specific behavior and version differences.
  The [offline index](assets/vitest/index.md) covers selected v4 and v5 topics.
