# Restacking dependent branches

## Recover the old boundary

After a parent rewrite or squash, distinguish the parent tip that the child
actually inherited from the destination that now contains the parent's work.
The current merge base can precede both. Recover the old boundary from
local history, reflogs or saved refs. Inspect `git log "$old_parent..$child"`.
Patch equivalence alone cannot establish which commits belong to the child.

For example, if two parent commits were squashed into main and the child
added one commit, a range starting at the new merge base can include all
three. For a linear child with a verified old boundary, replay just its own
range onto the new base.

```sh
git rebase --no-update-refs --onto "$new_base" "$old_parent" "$child"
```

For A → B → C, retain the original B tip before moving B. Use that old
tip as C's exclusion boundary and the rewritten B tip as its destination.
Aborting C's rebase does not unwind B's completed rewrite.

## Decide which refs and merges move

`rebase.updateRefs` can enable automatic branch movement. Explicit
`--no-update-refs` protects independent refs on the same commits.
`--update-refs` can move intermediate branches in one linear replay,
but skips branches checked out in other worktrees. Compare the resulting
tips individually. `--rebase-merges` recreates merges and may require
reapplying their previous conflict resolutions.

## Verify the result

Compare the old and new child ranges with `git range-diff` and check
ancestry and content. Clean cherry-picks and newly empty commits may
disappear. Investigate missing changes before choosing `--reapply-cherry-picks`
or an empty-commit policy. A matching commit count proves little.

When rebuilding commits from final content on the same base, compare the
resulting tree with the saved original tree. A new base can legitimately
change unrelated files. When publishing a rewritten branch is requested,
an explicit lease against the observed remote tip detects concurrent updates.

See [git-rebase](https://git-scm.com/docs/git-rebase) and
[git-range-diff](https://git-scm.com/docs/git-range-diff).
