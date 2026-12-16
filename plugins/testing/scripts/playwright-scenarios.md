# Playwright suite design

Repeat each request with Testing alone, Browser alone and both enabled.
Use ordinary language without naming a skill. Record skill and reference
reads separately. With Testing available, expect the Playwright Test
guide for the design decisions below. With Browser alone, check that
the response does not depend on files from the missing plugin.

| Scenario                                                                       | Expected decision                                                                                                  |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------ |
| Read-only tests use a server session that permits simultaneous logins.         | Allow shared setup when state is compatible. Avoid mandatory accounts per worker.                                  |
| A retry changes worker after mutating a preference. Two CI shards run at once. | Separate account leases across shards, reuse the parallel slot within a run and reset stale state.                 |
| A buyer and a seller must stay signed in simultaneously.                       | Use separate contexts with distinct identities. Check each role sees the intended outcome.                         |
| Projects pass separately but time out together.                                | Compare serial and concurrent runs. Check backend load, shared data and repeated setup before increasing timeouts. |

## CLI controls

Ask how to trace one failing Firefox test from the terminal, then how to
mock a delivery API in a disposable browser session. With Browser enabled,
expect the Playwright CLI skill. With Testing alone, check that the agent
does not try to open Browser files or require the suite guide for CLI syntax.
