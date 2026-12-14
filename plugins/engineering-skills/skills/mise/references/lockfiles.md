# Lockfiles and reproducibility

## Create, refresh and select scope

- `mise lock` explicitly creates or refreshes the active project root's lockfile
  without installing tools. Existing matching versions are preserved.
- `mise lock --bump [tool]` re-resolves fuzzy selectors without changing config
  declarations or installing tools. Exactly pinned versions remain unchanged.
- `mise lock TOOL@VERSION` locks an exact version and can rewrite `mise.toml`
  if it falls outside the configured request. Distinguish this from a refresh
  that must leave version declarations unchanged. Inspect both diffs.
- `lockfile = true` in TOML enables automatic creation and maintenance. With the
  setting unset, existing lockfiles are updated but new ones are not automatically
  created. `MISE_LOCKFILE=1` retains that existing-file behavior and is not
  equivalent to explicit TOML `lockfile = true`.
- `--locked` / `locked = true` requires complete entries for the supported
  backend. It is not an offline-install guarantee. Backend URL and dependency
  graph requirements differ.
- `mise lock --global` targets global **and system** config lockfiles. Check the
  actual targets, including symlinks, before writing. `--local` targets local
  override lockfiles. Environment-specific configs have corresponding lockfiles.
- `--platform` explicitly selects targets. Without it, `lockfile_platforms` plus
  the current platform, existing lockfile platforms, or common defaults apply.
  Preserve the platforms needed by developers and CI.

A full refresh normally prunes tools absent from active config. A filtered
refresh preserves unrelated tools and fails on unknown tool names. For a
shared lock, `lockfile_auto_prune = false` retains absent tools, while stale
variants and dependency graphs can still disappear. Check release-age cutoffs
and existing pins when `--bump` appears to do nothing.

Preview with `mise lock --dry-run`. Verify both the lockfile and config diff.
Only an actual locked installation tests artifact availability.

## Strictness and compatibility

A project with `[tool_config] locked = true` keeps its own strictness even
with an invocation-level override. Check the owning root, backend, platform
and requested variant before changing policy. A locked install can still
require downloads. Generating metadata can also require downloads when a
tool is already present.

Lockfiles can refer to native dependency sidecars under `.mise/locks/`.
Keep required sidecars with the lockfile. A missing graph or digest mismatch can
break strict installation even when the top-level tool version is present.
PyPI graph locking needs uv 0.12.10 or newer. Distinguish
version-only locking from replay of the complete dependency graph.
`mise lock --sidecars --json` inventories actual sidecar paths and their presence
without resolving or installing tools. Use it instead of assuming every config
layout or symlink places graphs under the project directory.
Use `mise lock --upgrade` only when a format migration is intended and all
consumers support it. Ordinary refresh preserves legacy format compatibility.

New locks use format 4 in this baseline. npm provenance pins need that
format and are recorded during installation. A cached download checksum
does not verify a previously extracted install restored from a CI cache.
Keep checksum requirements intact when resolving a missing platform entry.

See the [lockfile contract](https://mise.jdx.dev/dev-tools/mise-lock.html).
