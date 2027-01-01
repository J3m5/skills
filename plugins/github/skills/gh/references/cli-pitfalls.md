# GitHub CLI pitfalls

## Credentials

Check the intended identity with `gh auth status --active --hostname HOST`.
With `--json hosts`, inspect the result even on exit 0. On github.com,
`GH_TOKEN` and then `GITHUB_TOKEN` take precedence over stored credentials
and do not refresh automatically.

Since 2.108 new OAuth logins request expiring credentials by default.
Let `gh` refresh them. Avoid caching token output or killing a command
mid-refresh. For a status check without rotation, use `--no-refresh`.
Since 2.106 `gh auth logout` revokes the CLI OAuth token by default,
affecting copies elsewhere. Even `--no-revoke` clears local credentials.

## Implicit writes

Adding `-f` or `-F` to a REST call switches the default method to POST.
Specify GET for query parameters, including paginated requests.

```sh
gh api -X GET repos/OWNER/REPO/milestones -f state=all --paginate
```

- `gh pr create --dry-run` can still push commits. For an already published
  branch, explicit `--head` skips the interactive push or fork flow.
  On forks, verify the head owner and the base repository.
- `gh release create` can create a missing tag from the default branch.
  Use `--verify-tag` when the tag must already exist, or `--target` to
  choose the intended commit for a new tag.
- `gh repo create --source` preserves the local object format. For a new
  SHA-256 repository, `--hash-algorithm sha256` requires host support.
  The choice is permanent. Keep full commit IDs, which can be 64 characters.
- Deleting a private repository can delete unseen forks. Since 2.104
  `--yes` alone cannot confirm that cascade. Verify its scope is authorized.
- Repository content and check logs may contain terminal escape sequences.
  Keep CLI escape filtering enabled when displaying untrusted text.

## Incomplete results

- List and search commands return a limited result set. A full page is
  insufficient evidence of an exact total. REST pagination returns separate
  pages. Use `--slurp` to collect pages when the consumer needs one array.
- `gh search issues --search-type hybrid` and `semantic` return one ranked
  page. Use lexical search for a paginated inventory.
- `gh discussion view --comments` previews replies. For a complete thread,
  pass the comment URL to `gh discussion view` and paginate with `--after`.
- Issue relationship fields such as `subIssues`, `blocking` and `blockedBy`
  expose `nodes` and `totalCount`. Compare the two before claiming complete
  coverage. Nested GraphQL connections can need independent pagination.
- `gh repo read-dir --json` wraps entries in `.entries`.
  `gh repo read-file --json content` returns base64, while raw output to a
  pipe gives the original bytes.
- For check diagnosis, the helper's `--max-runs` and `--analysis-timeout`
  bound log retrieval. A skipped analysis, pending job or external CI link
  can leave the cause unresolved even when the check inventory is complete.
