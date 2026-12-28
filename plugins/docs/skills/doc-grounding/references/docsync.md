# Choosing a documentation snapshot

Keep three questions separate.

- Which dependency or deployed revision did the project select?
- Which source, revision, paths and transformations produced this content?
- Which verified bytes can other consumers reuse?

Identical content can have different provenance. The same source can yield
different content when the selected paths or transformation change.
Keep version selection with each project. Make its view disposable only
after testing offline reconstruction. Separate fetching from adoption.
Leave existing snapshots intact on mismatch.

## When the project uses docsync

Inspect the project's installed CLI and recipe schema. In the schema 1
workflow, a recipe maps a dependency to documentation. The version
alignment may be exact, series-based, a dated snapshot or floating.
Review fallbacks. For example, an unversioned HTTP guide cannot prove
behavior at a specific package version.

Read the project lock `docs.lock` and generated `.docs/index.json` together.
Compare the package version, documentation alignment, snapshot ID and
object ID. Follow the generated path. A single selected Git directory
may appear directly at the view root. The object identifies content and its transformation. The
snapshot also identifies its provenance. Never hand-edit the generated
view or share a writable project lock across repositories.

With the matching CLI, run these from the project root after reviewing
existing files. Even an offline sync can write the generated view.

```sh
docsync sync --help
docsync sync --offline --frozen
```

For intentional adoption, review the project recipe, run the supported
sync for the selected dependency, inspect the lock diff and replay in a
disposable project copy without network access. Verify representative
pages as well as IDs. A warm cache alone does not demonstrate a cold
rebuild from a mutable URL.

## When another tool owns the source

Use the [shared workspace](shared-workspace.md) for executable source
clones, arbitrary Git subtrees and files pinned by digest. Keep existing
format-specific validators for RST, OpenAPI and image-derived sources.
Check support before using docsync for any particular ecosystem or
format. These workspace profiles are independent of the docsync schema.
Use the [snapshot importer](git-import.md) for a standalone docs export
when a full source checkout is unnecessary.
