# Branches and worktrees

## Base, name and tracking

For a branch carrying current work, HEAD retains local commits, including
a detached tip. An unborn branch has no starting commit. When a fresh remote
base is requested, identify its remote and ref explicitly. A local branch,
tag and remote-tracking ref can share a short name.

```sh
git fetch --no-tags "$remote" "refs/heads/$branch"
git rev-parse --verify 'FETCH_HEAD^{commit}'
```

Capture the fetched object ID before another fetch replaces `FETCH_HEAD`.
Custom fetch mappings may leave the expected remote-tracking ref stale.
The base and the tracking relationship are independent. For a new topic
that should start at a resolved tip without inheriting an upstream, use
`git switch --no-track -c "$name" "$tip"`. A collision with an existing
branch calls for distinguishing reuse from replacement. `-C` can reset it.
`git check-ref-format --branch` expands previous-checkout syntax like
`@{-1}`. Compare its output with the input when validating a literal name.

## Checkout isolation

`git worktree list --porcelain -z` identifies branches already checked out.
Follow the host's placement and attachment conventions for managed worktrees.
For a new branch, `git worktree add --no-track -b "$name" "$path" "$tip"`
creates both in one operation. For an existing available branch, omit `-b`
and supply its name after the path.

A dirty checkout can coexist with a new one. The new checkout starts at
committed content. Uncommitted edits, dependencies and ignored files require
separate handling. Most refs and `info/exclude` are shared. HEAD and the
index belong to each checkout. Git 2.56 supports `includeIf "worktree:…"`
based on the checkout's real path. Compare `git config get --show-origin
--show-scope <key>` inside each affected checkout for hook or signing differences.

## Cleanup boundaries

Before removing a checkout, account for [untracked and ignored files](inspection.md).
Removal leaves the branch. `worktree prune --dry-run` previews stale metadata.
A locked or temporarily unavailable checkout may still be in use. For an
external move, `worktree repair` can reconnect the administrative files.

`git branch --dry-run --delete-merged "$upstream_pattern" "$branch_pattern"`
checks each matching branch against **its own configured upstream**.
A branch merged into main may lack an upstream entirely. Missing upstreams,
checked-out branches and `branch.<name>.deleteMerged=false` can exclude
candidates. Compare the preview with the intended set before deletion.

See [git-branch](https://git-scm.com/docs/git-branch) and
[git-worktree](https://git-scm.com/docs/git-worktree).
