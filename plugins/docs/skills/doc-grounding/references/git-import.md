# Git source import

Prefer Git when original Markdown, RST, examples or relative links must
survive intact, or when [mdzilla](mdzilla-export.md) cannot export the source.
Verify the actual upstream ref and docs subtree. Package versions and tag
names can differ. Prefer a commit SHA for reproducibility when tags may move.

For a new [managed snapshot](mirror-storage.md), run from the skill directory
with a verified repository, ref, subdirectory and destination.

```sh
python3 scripts/import_git_snapshot.py \
  --repo "$REPO" --ref "$REF" --subdir "$DOCS_PATH" \
  --dest "$SNAPSHOT" --name "$NAME" --kind project-dependency \
  --installed-version "$VERSION" --fetch-date "$FETCH_DATE" \
  --notes "$SOURCE_NOTES"
python3 scripts/verify_snapshot.py --snapshot-dir "$SNAPSHOT" \
  --expect-name "$NAME" --expect-installed-version "$VERSION" \
  --expect-selected-ref "$REF"
```

Use `--kind system-tool` for system tools. Omit `--subdir` to copy the whole
checkout. The importer fetches a shallow checkout before copying the subtree.
For large repositories, a sparse checkout with equivalent provenance can
reduce transfer. Retain required licenses and supporting files from the same
ref. Record any exporter limitations in the notes.

Use `--replace` only for an intended replacement. For an existing managed
mirror, see [snapshot lifecycle](snapshot-lifecycle.md).
