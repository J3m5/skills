---
name: doc-grounding
description: Diagnose version mismatches, assess dependency compatibility and upgrades, verify API or tool behavior against primary sources, or manage documentation mirrors, docsync snapshots and shared upstream source clones for inspection and isolated trials.
---

# Versions and documentation

When a decision depends on a version, identify what governs it. Declared,
resolved, installed, running and deployed versions can differ. Check the
runtime, image digest, API revision or lockfile relevant to the symptom.

Respect pinned targets. For migrations, compare adapting the current version
with upgrading. Check affected runtime, build, test and tooling consumers,
including peer dependencies and type packages. When retiring a workaround,
check whether the original issue still affects supported versions.

For external behavior, prefer matching primary sources. Check a local mirror's
scope and ref. A recent fetch or matching major version alone cannot establish
an exact match. Resolve discrepancies using local wrappers, installed code
or a focused test. State remaining uncertainty and defer changes that depend
on unresolved compatibility.

## Source code and documentation

Look for an existing project mapping or the machine's shared reference
workspace before cloning. Check the project's pin and the local content.
Keep original checkouts for reading. Run experiments in independent copies.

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
