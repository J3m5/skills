# Mirror storage and provenance

Use the requested or project-defined location. Reuse an existing mirror or
retained version when its coverage and revision match. Common roots are
`.agents/docs/` within a project and `~/.agents/docs/` for shared sources.
Resolve `scripts/` relative to the skill, and project paths relative to the
project root. Absolute paths avoid ambiguity between the two.

Managed mirrors use `system-tool` or `project-dependency`. Record the source,
revision or URL, installed version, fetch date and limitations in
`manifest.json`. Check the package-to-tag mapping separately. Ad hoc project
material can use a provenance note outside this schema.

Keep raw upstream pages separate from local guidance. Refreshing a snapshot
replaces its tree, so preserve or regenerate local indexes and checksums.
For a root that maintains a catalog, regenerate it after installation.

```sh
python3 scripts/update_catalog.py --docs-root "$CATALOG_ROOT"
```

The catalog supports direct snapshots and one grouping level. Staging and
backup directories are excluded. A ready snapshot with no active files is
reported as `empty`. [Verification](snapshot-lifecycle.md) checks content
counts and the expected manifest fields.
