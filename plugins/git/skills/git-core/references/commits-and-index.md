# Commits and the index

## Select a snapshot

| Intended content                                 | Git behavior                                                                                                                                              |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Current index                                    | Plain `git commit` records all staged paths. Re-adding a partially staged file takes its working copy.                                                    |
| Entire named files                               | `git commit --only -- <paths>` uses working copies of paths known to Git and normally leaves other staged paths alone. Supplying paths implies this mode. |
| Selected staged hunks while other work is staged | Neither shortcut isolates that subset. Preserve the existing staged and unstaged versions independently before changing the selection.                    |

Compare `git diff --cached -- <paths>` with `git diff -- <paths>`.
A single diff against HEAD can hide edits that cancel each other.
Suppose A has a staged change, then its working copy returns to HEAD.
Committing A and a modified B together with `--only` can succeed with
only B in the commit **and erase A's staged change from the index**.
A review of the resulting commit alone misses the loss.

`--` ends option parsing. Git still interprets pathspecs. A quoted
`'[abc]'` can also select files named `a`, `b` or `c`.
Use `git --literal-pathspecs add -- "$file"` for exact names.
NUL-delimited input preserves filename boundaries independently of matching.

## Conflicts

Inspect `git ls-files -u -- <path>` before staging. For a repository-relative
path such as `src/app.js`, `git show :2:src/app.js` reads stage 2 directly.
Stage 1 is the base when present. In a merge, stage 2 (ours) is the current
side and stage 3 (theirs) is the incoming side. During a
[rebase](https://git-scm.com/docs/git-checkout), ours is the new base plus
commits already replayed. Theirs is the commit being replayed.

In a modify/delete conflict the deleted side has no stage. Check whether
the change belongs at a renamed path. Stage the intended file with
`git add -- <path>` or confirm its deletion with `git rm -- <path>`.

Resolve source inputs first. Regenerate derived files with the project's
toolchain. For a lockfile, preserve intentional resolutions from both sides
and review the resulting dependency diff for unrelated changes.

On Git 2.56, `git add --resolved -- <paths>` stages only matching unmerged
paths. A remaining conflict marker in any selected file blocks the whole
selection. Marker-free binaries and deletions qualify too. Inspect the
resolution itself. Continuing an interrupted merge or rebase is a separate
decision.

## Commit messages

Follow explicit user instructions and the repository's message, trailer
and signing rules. Otherwise write in English using Conventional Commits.
Summarize the main outcome in the subject. Use a scope when it helps locate
the change and mark breaking changes with `!` or a `BREAKING CHANGE:` footer.

Include both sections by default, even for small changes.

- **Why** explains the problem, its consequences and the reasoning behind
  the decision. Mention constraints or rejected alternatives when they
  explain a significant trade-off.
- **What changed** lists the meaningful behavioral, technical or architectural
  changes. Keep the detail proportional to the change. A short reason and
  one bullet can be enough.

```text
fix(export): preserve leading zeros in account codes

Why

Importers treated 0012 and 12 as the same account. Padding every code
to a fixed width would also change valid short codes.

What changed

- Write account codes as text in spreadsheet exports.
- Cover both codes in the same round-trip test.

Refs: #42
```

Keep optional trailers together at the end. Use only real references
and attribution for the change. Use plain section headings without
`#` because `commit.cleanup=strip` can remove comment lines even with `-F`.
Check the recorded message with `git log -1 --format=%B` when fidelity matters.

## Hooks

`git hook list --show-scope -z pre-commit` inventories configured and legacy
hooks without executing them. An absent event returns 1. Check `commit-msg`
separately. A pre-commit hook can add B to a commit limited to A.
Compare the actual commit with its parent and check both remaining diffs.
After a hook failure, inspect any edits the hook left behind before retrying.

See [git-commit](https://git-scm.com/docs/git-commit),
[git-add](https://git-scm.com/docs/git-add) and [git-hook](https://git-scm.com/docs/git-hook).
