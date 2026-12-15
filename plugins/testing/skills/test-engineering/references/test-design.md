# Behavioral test design

## Preserve the failure mechanism

Choose the smallest boundary that still contains the risk. An isolated
calculation can expose a threshold error. A broken route, schema mapping
or subscription usually needs a real connection between the affected
components. Additional mocks around that connection can hide the defect.

For a regression, reconstruct the trigger, relevant dependency behavior
and caller-visible failure. A missing import or setup error says little
about whether the test detects the bug. When comparing with a previous
revision, keep the test and relevant environment equivalent. Characterization
tests can preserve legacy behavior during refactoring. Check known defects
against the intended contract before recording expectations.

Pick inputs that distinguish plausible implementations. For interacting
rules, exercise reachable combinations. For stateful behavior, consider
recovery, repeated actions and effects that must never occur. Check existing
coverage through callers before adding scenarios.

## Faithful doubles

Stub the external input while keeping the decision under test real.
Preserve the response shape, error channel, ordering, cancellation and
subscription behavior that affect the outcome. A type-compatible stub can
still schedule callbacks differently from the real dependency.

- To test reconnection, expose the initial failure and observe a subsequent
  attempt. A stream that emits only success skips the trigger.
- To test client handling of a rejection, supply the relevant provider
  response. Only provider or integration evidence establishes which requests
  the provider accepts.
- A once-only delivery or a forbidden write after disposal can justify a
  call assertion. Incidental internal calls usually change during refactors.

## Asynchronous races

For a latest-request-wins contract, start A and keep it pending. Start B,
resolve B, then release A. Wait for A's completion path to settle and verify
that B remains visible. An assertion immediately after B resolves also
passes when A later overwrites it.

Control the clock for timer policy and completion signals for pending work.
Keep repeated polling callbacks observational. Repeating the action can
create the success being measured. Check teardown after failure for leaked
timers, listeners and shared state before increasing timeouts or retries.

After a UI transition, query the rendered controls again. A detached node
can still expose its previous value. Reduced motion or immediate rendering
may leave scheduled callbacks active.

For a disputed assertion, see [test oracles](test-oracles.md).
