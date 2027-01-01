# Verify a release

For provenance, use `gh release verify TAG` to check the release attestation
or `gh release verify-asset TAG FILE` to check a local file against it.

## Is a PR included in the release?

Identify the release by its tag, which can differ from its display name.
Check that the PR was merged before interpreting its merge SHA. An open
PR can have a temporary test merge commit.

Compare the merged commit as the base and the release tag as the head.
Use resolved SHAs if the tag would be ambiguous in the API path.

```sh
gh api "repos/OWNER/REPO/compare/${MERGED_SHA}...${TAG}" \
  --jq '{status, ahead_by, behind_by}'
```

- `identical` or `ahead` with zero commits behind confirms ancestry.
- `behind` or `diverged` excludes that exact commit from the tag's history.
- A missing SHA or failed comparison leaves the result unknown.

Ancestry alone cannot establish whether the fix is still effective.
A revert may undo it. A cherry-pick or backport may carry the same change
under another SHA. For questions about behavior, check the relevant diff
or source at the release tag.
