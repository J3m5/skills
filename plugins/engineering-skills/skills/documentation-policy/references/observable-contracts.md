# User-facing interfaces

Executable definitions establish what the implementation accepts. Approved
requirements establish what people can rely on. A maintained example, CLI help
or README can explain how to use the interface. Link to the authoritative
definition for details that would otherwise drift.

## What readers can lose during consolidation

| Interface        | Details to preserve when relevant                                                                          |
| ---------------- | ---------------------------------------------------------------------------------------------------------- |
| Configuration    | Minimal working input, omissions, defaults, required fields, ordering, limits and rejected syntax          |
| Stored formats   | Serialized names, identity, hashing, encoding, canonical order, lifecycle and handling of unknown versions |
| CLI              | Effective defaults, flags, environment, interactions between options, exit status and failure behavior     |
| Public API       | Stability guarantees, lifecycle, errors, supported versions and integration examples                       |
| Generated output | Generator, inputs, update path and guarantees consumers depend on                                          |

For example, a schema may allow a missing field while the application
chooses different defaults depending on the environment. Preserve the
selection rule and an example where the difference matters.

## Evidence

Check examples taken directly from the maintained document with the real
parser, schema or built CLI where available. For serialized data, test a
round trip when representation matters. Compare exact bytes only when the
format guarantees them.

Generated signatures can omit runtime constraints. Check them against the
relevant implementation and keep curated guidance outside generated sections.
Separate planned fields from supported ones. Preserve acceptance criteria,
compatibility matrices and rationale that cannot be recovered from individual
test names.

A gap in validation is worth reporting. Adding a generator or a CI gate
depends on the requested scope.
