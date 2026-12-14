# Snapshot lifecycle

Keep the active snapshot at a stable path. For supported version lines,
migration comparisons or reproducibility, retain older copies under
`history/<version-or-ref>/`. Archive the outgoing version separately if
needed. Refresh and Git import with `--replace` preserve retained history
and reject conflicting upstream history. Cleanup is a separate operation.

## Refresh and migration

```sh
python3 scripts/refresh_snapshot.py --snapshot-dir "$SNAPSHOT" --dry-run
```

Inspect `snapshot/` under the returned `temp_dir`. A dry run retains the
export for inspection and leaves the active tree unchanged. Omit `--dry-run`
to fetch again and install. The scripts stage beside the destination and
restore the previous tree if installation fails. Progress goes to stderr,
and the JSON summary goes to stdout.

- Git and `gh:` sources accept `--selected-ref` to change the fetched revision.
- For HTTP, npm and local sources, change `--source` to the versioned URL or
  path. A ref alone cannot change those sources.
- Set `--installed-version` when the dependency version changes. Check its
  relationship to the actual source and document approximate matches.

## Verification

```sh
python3 scripts/verify_snapshot.py --snapshot-dir "$SNAPSHOT" \
  --expect-installed-version "$VERSION"
```

Verification, import and refresh apply `--min-files` (default 1) to active
files. The verifier and [catalog](mirror-storage.md) report the total
`file_count` alongside active, history and metadata counts. The root
`manifest.json`, `catalog.json` and retained `history/` cannot satisfy the
threshold. Inspect representative pages for fidelity and coverage.
