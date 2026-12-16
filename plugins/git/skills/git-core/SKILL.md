---
name: git-core
description: Manage local Git branches, commits and worktrees, resolve conflicts, rewrite dependent branches, or diagnose Git state and performance.
---

# Git Core

A path can have three different versions in HEAD, the index and the working
tree. Identify which one should survive in the commit and which edits should
remain local. A commit restricted to named paths can still replace staged
content. Hooks can change the recorded tree.

For commit messages, follow explicit user instructions and repository
conventions first. Otherwise use Conventional Commits in English with both
plain-text sections, `Why` and `What changed`. See the
[message example](references/commits-and-index.md#commit-messages).

Before rewriting history, identify the old tips and which refs may move.
Linked worktrees share branch refs but have separate indexes. Distinguish
a local rewrite from publishing it.

- [Branches and worktrees](references/branches-and-worktrees.md) for bases, tracking and cleanup.
- [Commits and index](references/commits-and-index.md) for partial staging, conflicts and hooks.
- [History](references/history.md) for single-commit corrections.
- [Restacking](references/restacking.md) for dependent branches and squash merges.
- [Inspection](references/inspection.md) for machine-readable state and latency.

Examples cover Git 2.56.1. Check installed help for experimental commands.
