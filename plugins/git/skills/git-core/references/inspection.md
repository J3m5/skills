# State inspection and latency

## Observing local state

```sh
git --no-optional-locks status --porcelain=v2 --branch -z --untracked-files=normal
```

Ordinary status can refresh index metadata on disk. Disabling optional
locks avoids that write during inspection. Other commands can still write
objects or start helpers. Explicit untracked-file reporting overrides
`status.showUntrackedFiles=no`. Normal mode can collapse untracked directories.
Use `--untracked-files=all` for individual paths and `--ignored` when checking
what a checkout removal could discard.

Parse the documented record types and NUL separators. A rename or copy
record has a second pathname. Branch headers describe tracking. To compare
another base without changing tracking, use a one-off
`git -c status.compareBranches="$base" status --short --branch`.

## Batch queries

- `git for-each-ref --format=…` can report tips, upstreams and worktree paths together.
- Experimental `git repo info -z path.gitdir.absolute path.commondir.absolute`
  returns key, newline and value per NUL-terminated record. The two paths
  can differ in linked worktrees.
- Experimental `git last-modified --recursive -z -- <paths>` identifies
  file-level changes including renames and mode changes. Line attribution
  requires a different query.

## Diagnose slow status

Compare repeated calls with and without untracked discovery to isolate
directory traversal. Omitting untracked files changes the answer.
Check `git version --build-options` and the filesystem before considering
the built-in monitor, available on supported Linux builds since 2.55.

`core.fsmonitor=true` can start a background daemon and replace a configured
hook. Repository-local changes can affect other worktrees. For requested
tuning, check `git fsmonitor--daemon status` and compare tracked and
untracked results as well as timings. Stopping the daemon alone leaves
its startup setting in place. Check `git update-index --test-untracked-cache`
before enabling `core.untrackedCache` on an unfamiliar filesystem.

See [status formats](https://git-scm.com/docs/git-status) and
[filesystem monitoring](https://git-scm.com/docs/git-fsmonitor--daemon).
