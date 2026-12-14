# Documentation audits

## Knowledge at risk

For substantial moves, track the audience, intended requirement, observed
behavior, surviving source and reason for each removal. A working map can
help with a large consolidation. Compare the final diff with that map.
Look for contradictions in meaning even when the words differ.

For example, if the CLI accepts an undocumented option while the support
policy excludes it, report the discrepancy. Making an option discoverable
as supported requires evidence of the intended guarantee.

## Reachability

Choose entrypoints by [owner and audience](placement-and-surfaces.md).
A contributor may start from a README, an operator from a generated site,
and an agent from a plugin catalog. Include relevant untracked sources
within scope. Keep independent application checkouts separate.

For a broad audit, trace paths from each relevant root. Follow local links,
indexes, redirects and generated navigation. Account for manifest entries,
automatic discovery and configured search paths. Verify those routes with
the actual consumer when possible.

- Two documents linking only to each other can both be unreachable.
- A skill discovered through a plugin can have no incoming Markdown links.
- A file available to an agent can still be invisible to a human reader.

A link checker can verify individual edges. Reachability also depends on
where the audience starts. Confirm missing routes before declaring orphans.

## Targeted checks

- After moves, check incoming links and anchors using the project's renderer
  conventions. Prefer the repository's existing Markdown check. Where
  available, `rumdl check --no-cache` can verify local paths (MD057) and
  heading fragments (MD051) offline. Include both linking and target files
  in one run to catch stale cross-file anchors. Check external URLs separately.
- For policy frontmatter, detect duplicate keys and apply the repository's
  schema, including conditional fields and its policy on unknown fields.
- For generated references, use an existing check mode or compare temporary
  output with the committed copy. Preserve rationale outside generated blocks.
- Check [interface examples](observable-contracts.md) against the relevant
  executable. Identify what was checked, what remains uncertain and any
  changes to instructions loaded automatically.
