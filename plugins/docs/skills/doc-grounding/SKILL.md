---
name: doc-grounding
description: Verify API or tool behavior for a specific version, diagnose compatibility and upgrade issues, or manage local documentation mirrors and upstream source clones.
---

# Versions and documentation

When a decision depends on a version, identify what governs it. Declared,
resolved, installed, running and deployed versions can differ. Check the
runtime, image digest, API revision or lockfile relevant to the symptom.

Respect pinned targets. For migrations, compare adapting the current version
with upgrading. Check affected runtime, build, test and tooling consumers,
including peer dependencies and type packages. When retiring a workaround,
check whether the original issue still affects supported versions.

## Source code and documentation

Start with local evidence that matches the target version. A project may
have its own docs, a DocSync selection or a shared upstream checkout.
Check that the reference covers the question. A catalog entry or a recent
fetch alone cannot establish a match.

Use primary sources online for gaps, current information or requested
research. Resolve discrepancies with installed code, local wrappers or
a focused test. State remaining uncertainty and defer changes that depend
on unresolved compatibility.

Reuse existing references before cloning. Keep shared checkouts intact
and run experiments in independent copies.

- [Shared Git repositories, project pins and trials with mise](references/shared-workspace.md)
- [docsync, provenance, immutable content and offline reconstruction](references/docsync.md)

## Documentation mirrors

A lookup alone needs no persistent copy. For requested mirrors or repeated,
offline or reproducible use, follow the project's storage conventions.

- [Storage, manifests and catalogs](references/mirror-storage.md)
- [Git import for faithful versioned sources](references/git-import.md)
- [mdzilla exports and fidelity checks](references/mdzilla-export.md)
- [Refresh, pinning and retained history](references/snapshot-lifecycle.md)

Check representative content before replacement. Preserving history does
not automatically archive the current version.
