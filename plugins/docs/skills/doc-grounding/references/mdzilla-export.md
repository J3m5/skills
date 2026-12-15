# mdzilla export

Use `mdzilla` for browsable Markdown exports. For exact source structure,
prefer [Git import](git-import.md) when upstream files are available.

| Source                  | Example                             |
| ----------------------- | ----------------------------------- |
| Local file or directory | `/absolute/path/to/docs`            |
| Pinned GitHub subtree   | `gh:owner/repo/path/to/docs#v1.2.3` |
| npm                     | `npm:package-name`                  |
| HTTP                    | `https://example.com/docs/`         |

Pin a GitHub tag or commit when matching a version. An HTTP section URL can
export a wider graph via `llms.txt`. Check scope and compare representative
headings, code fences, tables and links with upstream. Successful exports can
flatten Markdown or contain only repository metadata. Preserve raw HTML, XML
or JSON when conversion loses meaning.

For a new [managed mirror](mirror-storage.md), set `SOURCE_TYPE` to `github`,
`http`, `npm` or `local`. Absolute local paths allow refreshes from other
directories.

```sh
mdzilla "$SOURCE" --export "$SNAPSHOT"
python3 scripts/write_manifest.py --output-dir "$SNAPSHOT" \
  --name "$NAME" --kind project-dependency --installed-version "$VERSION" \
  --source-type "$SOURCE_TYPE" --chosen-docs-source "$SOURCE" \
  --fetch-date "$FETCH_DATE"
python3 scripts/verify_snapshot.py --snapshot-dir "$SNAPSHOT"
```

Add `--selected-ref`, `--source-repo` and `--notes` when applicable.
[Refresh](snapshot-lifecycle.md) also supports legacy `mdzilla` and
`mdzilla-github` manifests.
