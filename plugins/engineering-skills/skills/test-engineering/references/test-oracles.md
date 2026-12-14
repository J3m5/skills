# Test oracles and fault detection

An oracle is the basis for deciding what is correct. Trace expectations
to a requirement, worked example, external format, domain law or independent
reference model. A literal copied from today's output can preserve the
same mistake as a helper that repeats production logic.

## Diagnose the gap

Suppose an invoice grants 10% off from 100 units. At 100 the expected
total is 90. Changing `>= 100` to `> 100` returns 100 instead.

| Observation                                                        | Diagnosis                            |
| ------------------------------------------------------------------ | ------------------------------------ |
| The check compares the total to itself                             | Tautology for the claimed discount   |
| The test only checks for a positive total                          | Weak assertion. Both 90 and 100 pass |
| No scenario reaches 100                                            | Missing boundary case                |
| Changing the internal helper name breaks an otherwise correct test | Implementation coupling              |

For a weak assertion, give a realistic wrong outcome that passes **all**
checks in the scenario, including helpers and teardown. Check for skipped
branches, empty iterations, swallowed failures and unawaited work. Presence,
absence, a subset or no exception can be the full promise. One assertion
may suffice. A focused test can protect a useful behavior even when a
different scenario is missing.

## Properties and snapshots

A round trip can expose information loss while an encoder and decoder
share the same format error. For interoperability, compare with an independent
wire example. A sort property checking order alone accepts an empty result.
Also preserve the input multiset, including duplicate counts. Keep a
reproducible failing input for generated cases.

A reviewed snapshot can define expected output or characterize legacy
behavior. Inspect changed values against the requirement before accepting
an update. Large unrelated diffs can obscure the regression.

## Probe a fault when the answer matters

Start with a reachable case, one plausible edit and the predicted observation.
If execution is useful and in scope, establish a passing baseline and inject
the fault in an isolated copy. Keep unrelated work intact. Compare the same
cases with and without the fault. When strengthening a test, demonstrate
that the revised assertion catches it and the correct implementation passes.

| Evidence                                                          | Supported conclusion                  |
| ----------------------------------------------------------------- | ------------------------------------- |
| Inspection alone                                                  | Predicted detection or gap            |
| Intended assertion fails with the fault active                    | Observed detection for that case      |
| Relevant cases execute and pass despite a changed outcome         | Observed survival in that scope       |
| No relevant tests ran, setup failed or a different error occurred | Inconclusive for assertion strength   |
| Timeout                                                           | Investigate nontermination separately |

A surviving change can reflect missing inputs, weak checks, a mocked boundary
or equivalent behavior. Agreement on one sample cannot establish equivalence.
Separate the tool's classification from the behavioral conclusion. Keep
distinct coverage when consolidating tests.

## Further reading

- Stryker on [mutant states](https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/)
  and [equivalent mutants](https://stryker-mutator.io/docs/mutation-testing-elements/equivalent-mutants/).
- [Assertion quality](https://github.com/dotnet/skills/blob/main/plugins/dotnet-test/skills/assertion-quality/SKILL.md)
  and [test gaps](https://github.com/dotnet/skills/blob/main/plugins/dotnet-test/skills/test-gap-analysis/SKILL.md)
  for counterexamples and evidence.
- [Test smells](https://testsmells.org/pages/testsmells.html) and
  [tautology patterns](https://github.com/brandhaug/skills/blob/master/remove-tautological-tests/SKILL.md)
  for review prompts. A pattern alone cannot justify deleting a test.
- [Testing best practices](https://github.com/adewale/testing-best-practices/blob/main/testing-best-practices/SKILL.md)
  and [WIO](https://github.com/workersio/skills/blob/main/plugins/wio/skills/wio/SKILL.md)
  for assessing the value of generated tests.
