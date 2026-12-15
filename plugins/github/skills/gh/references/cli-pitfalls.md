# GitHub CLI pitfalls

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
- Repository content and check logs may contain terminal escape sequences.
  Keep CLI escape filtering enabled when displaying untrusted text.

## Incomplete results

- List and search commands return a limited result set. A full page is
  insufficient evidence of an exact total. REST pagination returns separate
  pages. Use `--slurp` to collect pages when the consumer needs one array.
- Issue relationship fields such as `subIssues`, `blocking` and `blockedBy`
  expose `nodes` and `totalCount`. Compare the two before claiming complete
  coverage. Nested GraphQL connections can need independent pagination.
- `gh repo read-dir --json` wraps entries in `.entries`.
  `gh repo read-file --json content` returns base64, while raw output to a
  pipe gives the original bytes.
- For check diagnosis, the helper's `--max-runs` and `--analysis-timeout`
  bound log retrieval. A skipped analysis, pending job or external CI link
  can leave the cause unresolved even when the check inventory is complete.
