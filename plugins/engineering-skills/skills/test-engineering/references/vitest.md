# Vitest behavior that affects evidence

## Execution and selection

Use the project's installed runner, setup and test projects. For one-shot
execution, use the project's equivalent of `vitest run`. A file or `-t` name
filter can leave only skipped cases. Check the intended cases actually passed,
including any reported unhandled errors. A successful process can have zero
executed tests.

In the [pinned CLI guides](../assets/vitest/index.md#local-documentation),
`vitest list` uses static parsing by default in v5.0.3 and offers it as an
option in v4.1.11. Listing a case cannot establish that its body ran.

## Mocks and cleanup

With the module runner, `vi.mock` can be hoisted before imports. A factory
capturing a later variable can fail before setup. Modules imported during
setup may already be cached. Mocking an export does not intercept a direct
call inside the same module. Browser Mode uses native ESM with different
spying constraints. See [module mocking](../assets/vitest/shared/guide/mocking/modules.md).

| Operation                                        | State affected                                                         |
| ------------------------------------------------ | ---------------------------------------------------------------------- |
| `vi.clearAllMocks()`                             | Call history, keeping implementations                                  |
| `vi.resetAllMocks()`                             | History and implementations according to the installed reset semantics |
| `vi.restoreAllMocks()`                           | Original properties replaced by spies                                  |
| `vi.unstubAllGlobals()` and `vi.unstubAllEnvs()` | Changes made through the respective stub APIs                          |

A retained spy's history was cleared on restore in Vitest 3.1.3 and
preserved in 4.0.16 and 4.1.7. Recreate spies after restoring object
properties. Restore direct assignments separately.

## Clocks and asynchronous work

Await promise assertions, including `resolves`, `rejects` and `expect.poll`.
With fake timers in the pinned versions, `vi.waitFor` advances the clock
on each check. A wait can itself trigger a retry. To verify exact scheduling,
advance explicitly and observe just before and at the deadline.
`vi.setSystemTime()` changes the clock reading without running due timers.
Use async advancement for promise-based callbacks. Dispose resources while
their owning clock is active, then restore real time even on failure.

## Lint and mutation limits

Check the effective linter configuration for the test file. Oxlint's
[Vitest plugin](https://oxc.rs/docs/guide/usage/linter/plugins) is opt-in.
Rule names and defaults vary by version. An assertion-presence rule can
accept `expect(result).toEqual(result)`.

The [Stryker Vitest runner](https://stryker-mutator.io/docs/stryker-js/vitest-runner/)
can miss tests that reach code through HTTP when selecting by imports.
[Incremental results](https://stryker-mutator.io/docs/stryker-js/incremental/)
may predate dependency, configuration or snapshot changes. Check selection
and freshness before interpreting [mutation evidence](test-oracles.md).
