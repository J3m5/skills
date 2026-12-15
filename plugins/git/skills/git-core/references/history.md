# Single-commit corrections

[Git history](https://git-scm.com/docs/git-history) is experimental.
It rewrites a target and replays descendants without a resumable rebase.
It cannot resolve conflicts or handle merge histories. For a different
base or a stack with merges, see [restacking](restacking.md).

## Which versions survive?

| Operation | Effect on local work                                                                                                                                  |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `reword`  | Edits the target message while preserving the index and working tree.                                                                                 |
| `split`   | Interactively selects some hunks for a new parent and edits both messages. Paths narrow the candidates. The combined content should remain identical. |
| `fixup`   | Folds the **entire staged delta** into the target. Unstaged work remains. It has no path filter.                                                      |
| `drop`    | Removes a non-root, non-merge commit. Can update the index and working tree when HEAD changes. Overlapping local changes can block it.                |

`git commit --fixup=<target>` creates a new commit for later autosquash.
`git history fixup` rewrites immediately. The latter runs no Git hooks.
Check how the repository's validation and signing requirements will be met.
Rewritten objects have new IDs and cannot retain the original signatures.

## Ref scope and preview

The default `--update-refs=branches` can move multiple local branch tips
including a branch pointing directly at the target. Choose
`--update-refs=head` for a correction limited to the current HEAD.
A backup under `refs/heads/` can move with the rewrite. When a durable
recovery point is needed, `git refs create "refs/backup/$name" "$old_tip"`
refuses an existing name.

```sh
git history fixup "$target" --dry-run --update-refs=head --empty=abort
```

A preview can write objects even when refs, the index and working tree
stay unchanged. Reword and split can still prompt. For fixup and drop,
`--empty=abort` stops on newly empty commits instead of silently dropping
them. Compare the proposed refs with the intended scope. After a rewrite
check each affected tip, the resulting content and the remaining local edits.
