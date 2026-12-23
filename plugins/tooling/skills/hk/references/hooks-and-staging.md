# Git launchers and partial commits

## Which launcher ran?

Defining a hook in Pkl and registering it with Git are distinct operations.
Inspect `git config --show-origin --get-regexp '^hook\.hk-'`, `core.hooksPath`
and any legacy scripts. Git 2.54+ supports config-based hooks. Earlier Git
and `hk install --legacy` use scripts. Preserve foreign hooks and symlinks.

`hk install --global` requires Git 2.54+ and affects repositories with hk
config, including future clones. An existing global launcher usually makes
local installation skip. A forced local install or legacy scripts alongside
global hooks can trigger duplicate execution.

For `hk install --mise`, a local launcher expects Git to find mise on PATH.
A global launcher records its absolute path. `HK_MISE` affects future setup.
An IDE may inherit a different PATH from the interactive terminal.
Before adding a hook manager, inspect local install and uninstall options.
Test both on a disposable clone while preserving unrelated hooks.

## Validate outgoing commits

For a pre-push check of whole commits, preserve Git's four fields per
update (local ref, local object ID, remote ref, remote object ID). In hk
2.18.0, forward the [hook input](https://hk.jdx.dev/hooks.html) in the
pre-push steps mapping to an existing task that reads standard input.

```pkl
["ci"] {
  stdin = "{{hook_stdin}}"
  check = "mise run --raw ci:push"
}
```

With both `--from-ref` and `--to-ref` set, hk leaves this stream empty.
A single `to_ref` cannot represent a multi-ref push and HEAD can belong
to another branch. Keep `requires_ref_range = true` for actual range
checks, which can reject a multi-ref push.

Read all lines before launching children or redirect each child's stdin
from `/dev/null`. Reject malformed or unexpectedly missing input. Ignore
deletions, resolve each local object to a commit (including annotated
tags when in scope) and deduplicate only equivalent checks. Preserve
branch-specific conditions and distinct ranges. Propagate each failure.

Check inherited Git variables before running a task at a revision. See
[mise revision checks](../../mise/references/tasks.md#check-a-git-revision).
In a disposable repository, push a different branch with local edits,
then three refs at two commits and a deletion to a local bare remote.
Expect two checks for equivalent policies and none for the deletion.
Test the first push and a failure on the second commit. Verify the
original index, local edits and worktree list survive both outcomes.

## Which content was checked?

`hk check --staged` selects index paths but reads working-tree contents.
For example, stage trailing spaces and remove them only in the working tree.
The manual check can pass while a pre-commit hook with Git stashing rejects
the indexed spaces. Compare `git diff` and `git diff --cached` for that file.
Reproduce the installed launcher with `git hook run pre-commit` in a
disposable repository. The command can edit files and the index.

For a check-only pre-commit hook, verify `fix = false` on the hook and
test rejection without rewriting. For explicit repairs with hk 2.18.0,
inspect the fix scope and effects before `hk fix --safe --no-stage`.
Verify the staged diff is unchanged.

Shared steps normally fix, stage and stash during pre-commit. A formatter can
rewrite a whole file. For review before commit, `stage = false` alone may
still allow success. Combine it with `fail_on_fix = true` when fixes should
block. A manual `hk fix` normally leaves changes unstaged.

## Steps targeting another repository

A hook in a linked worktree may export GIT_DIR. Changing directory or using
`git -C` can still direct a nested command to the original repository. Before
any write, check the target with `git rev-parse --show-toplevel` and
`git rev-parse --absolute-git-dir` inside the step. Compare both paths with
the intended repository. Avoid dumping the entire environment.

For a step dedicated to an independent checkout, hk 2.17.0 supports this
entry inside the hook's steps mapping when the selected schema includes it.

```pkl
["fixture"] {
  clean_git_env = true
  check = "bash scripts/check-fixture.sh"
}
```

Use a read-only probe in a disposable linked worktree. Run the actual Git
hook, check that GIT_DIR is absent in this step and verify the target Git
directory. Compare against the same probe without the option. Keep Git's
environment for steps that must read the invoking hook's index, including
temporary indexes. Split steps that need both contexts. This option concerns
Git-local variables and provides no filesystem or credential isolation.

See [the hk change](https://github.com/jdx/hk/pull/2025).

## Interrupted restoration

Preserve both versions, the recovery message and the backup. In recent
versions inspect `git rev-parse --git-path hk-pending-stash` and
`git for-each-ref refs/hk/stash/`. Logs are per worktree. Older versions
may use the shared stash or patches under the common Git directory.
A subsequent run can restore an abandoned stash automatically on a clean
tree. For manual recovery, compare the index with the backup and account
for overlapping edits before applying anything. Verify both diffs afterward.

See [hook lifecycle and recovery](https://hk.jdx.dev/hooks.html).
