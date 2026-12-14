---
name: documentation-policy
description: Audit or consolidate repository docs, choose where durable guidance belongs, and review AGENTS.md rules.
---

# Documentation policy

Identify the reader and owning repository. Git tracking and a directory
named `.agents/` alone cannot establish who receives a document.

Distinguish observed behavior, intended requirements and historical rationale.
Flag discrepancies. Preserve usable examples, defaults and failure behavior
alongside executable definitions when people need to operate an interface.

Before removing guidance, verify the same audience can reach its replacement
or explain why the information is obsolete. Keep uncertain material until
resolved. A focused edit rarely needs a repository-wide audit.

For `AGENTS.md`, keep rules that change decisions and are costly to miss
or hard to infer. Check which instructions load from the relevant working
directories, including overrides. Moving a rule deeper can hide it from
sessions started at the root.

- [Placement](references/placement-and-surfaces.md) for shared and local workspaces.
- [Audits](references/audit-and-validation.md) for consolidation, reachability and validation.
- [Interfaces](references/observable-contracts.md) for CLI, API, configuration and stored formats.
