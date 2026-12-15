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

## Which content was checked?

`hk check --staged` selects index paths but reads working-tree contents.
For example, stage trailing spaces and remove them only in the working tree.
The manual check can pass while a pre-commit hook with Git stashing rejects
the indexed spaces. Compare `git diff` and `git diff --cached` for that file.
Reproduce the installed launcher with `git hook run pre-commit` in a
disposable repository. The command can edit files and the index.

Shared steps normally fix, stage and stash during pre-commit. A formatter can
rewrite a whole file. For review before commit, `stage = false` alone may
still allow success. Combine it with `fail_on_fix = true` when fixes should
block. A manual `hk fix` normally leaves changes unstaged.

## Interrupted restoration

Preserve both versions, the recovery message and the backup. In recent
versions inspect `git rev-parse --git-path hk-pending-stash` and
`git for-each-ref refs/hk/stash/`. Logs are per worktree. Older versions
may use the shared stash or patches under the common Git directory.
A subsequent run can restore an abandoned stash automatically on a clean
tree. For manual recovery, compare the index with the backup and account
for overlapping edits before applying anything. Verify both diffs afterward.

See [hook lifecycle and recovery](https://hk.jdx.dev/hooks.html).
