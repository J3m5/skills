---
name: documentation-policy
description: Audit or consolidate repository docs, choose where durable guidance belongs, and review AGENTS.md and CLAUDE.md rules.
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

Prefer `AGENTS.md` for instructions shared by Codex and Claude Code.
Check [which files load](references/placement-and-surfaces.md#agent-instructions)
from the usual working directories before moving rules. A project or
ancestor `CLAUDE.md` can hide shared instructions in Claude Code.
Keep only rules that change decisions and are costly to miss or hard to infer.

- [Placement](references/placement-and-surfaces.md) for shared and local workspaces.
- [Audits](references/audit-and-validation.md) for consolidation, reachability and validation.
- [Interfaces](references/observable-contracts.md) for CLI, API, configuration and stored formats.
