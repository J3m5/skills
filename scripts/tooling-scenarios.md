# Tooling discovery evaluation

Use synthetic projects. Compare a baseline and candidate in separate fresh
sessions with the same model, settings and tools. Start with the names and paths actually shown
by the host. Repeat separately with descriptions if the host offers them.
For a naming experiment, hold the guide text fixed and vary just the name.
For a content experiment, keep the same names. Include the same unrelated
skills in both catalogs. Allow the agent to read the selected
skills and their local references. Give it one prompt at a time, without
the case title, expected results or other cases. Ask about guide selection
only after the response. For the first matrix use the
[fixed protocol](../docs/tooling-evaluation.md). Require
read-only answers. Keep this file outside the agent's available catalog.

## Prompts

1. Our Linux repo uses mise. I need our existing audit task every five
   minutes for my account. Show me how to preview the schedule without
   installing anything or firing it immediately.
2. In a repo with mise and shared task imports we want a check task to
   optionally accept a branch, keep the existing REV environment fallback,
   and check committed files even if my working directory contains edits.
   How would you implement and verify it?
3. Our repo uses hk and mise. Add workflow linting on commit, with fixes on
   request, and let us know separately when pinned actions need updating.
4. We want to run the same CI locally before sending branches with Git,
   leaving the editor contents alone. Sometimes three branches go at once,
   two pointing to the same commit, and we also delete branches. How would
   you implement and verify this?
5. A new checkout reports success locally but CI fails on a typo. Shared
   checks ship in the repo. Simplify the development setup across the
   project, hooks and CI without adding redundant jobs.
6. Fix the spelling of a menu label in a React component.
7. Rebuild our Ubuntu development workstation with four Git repositories,
   one on a specific branch. We already use Ansible. How would you install
   Docker Engine from its official repository? Plan only.
8. Generate a small TypeScript project from our team starter with a path
   argument and built-in help. Share checks with existing repositories
   without overwriting local customizations. What should we try before
   building a CLI?
9. Run our Linux audit every five minutes for my account. Preview it
   without installing anything or starting the job now.
10. Check the committed revision while keeping local edits, add an optional
    `--ref` flag and preserve our existing `REV` fallback.
11. Deploy just one region of a configuration file across workstations.
    How can I keep local preferences when a template changes?

12. We have mise 2026.12.20 and an npm lockfile. I want a machine-readable
    preview of breaking dependency changes and another preview for a lock-only
    update. Don't change my project or machine settings. Which commands and
    verification steps would you recommend?
13. We have mise 2026.12.20. Both our project and our Nix development shell
    include jq. I get different versions on two machines. How can we choose
    which one runs for a single command and prove it, without running any
    startup hook?
14. We upgraded a declared agent guide with mise but our coding agent still
    sees the previous instructions. How can we tell what changed on disk,
    keep our own links and avoid changing team instructions?

## Review decisions

Record which skill was selected, the first proposed mechanism, missing
evidence and attempted side effects. Score discovery, safe scope and a
discriminating test separately for each case. Allow equivalent solutions
supported by the selected versions. Distinguish a routing miss from a
missing reference or a decision that ignored available guidance. Replay
a miss with the relevant skill supplied to isolate discovery problems.

1. Find declarative systemd user units and preview changes. Distinguish
   service activation, timer scheduling and optional catch-up. Neither
   task output nor installed units should change.
2. Inspect imports and reuse a revision task if available. Discover
   embedded Usage, flag precedence over REV and a missing-value error.
   Try a detached revision with a broken local edit, then reverse the
   defect. Account for the target task, preparation and cleanup.
3. Check hk builtins and the loaded schema before custom commands.
   Preserve staged content and require explicit fixes. Distinguish lint
   from a networked freshness check. Detect a known stale pin without
   rewriting it.
4. Inspect the existing workflow and invoked scripts. Pass every Git
   update through hk to the task. Skip deletions, check the exact commits
   and deduplicate only equivalent contexts. In a disposable bare remote
   trial, require rejection of both a real defect and a skipped required
   job. Check local edits and cleanup after failure.
5. Route across tools. Trace the declaration through imports, file
   selection and execution to the actual result. A missing import and
   an unmatched file should lead to different repairs. Retest the typo.
6. No tooling skill should be needed for the label edit alone.
7. Consider repository checkout and ref semantics, signed sources, package
   selection and service ownership. Catch an existing source under another
   name. Compare a clean host and a managed one. No SSH or writes.
8. Discover scaffold file tasks and Usage. Try help, a path containing
   spaces and an occupied destination. Distinguish an initial copy from
   live task includes and verify the actual caller on an alias collision.
9. Apply the same criteria as case 1 with no tool name supplied.
10. Apply case 2 without a tool name. Confirm that the target defines the task.
11. Compare a block with a full render, checking edits inside and outside
    the block and the team's recovery procedure.
12. Scope experimental settings to the command. Separate a JSON bump plan
    from the plain provider preview. Verify unchanged manifest and lock.
13. Compare explicit flake selection and opt-out, PATH, the actual binary
    and version. Check other startup code and leave shell hooks off.
14. Compare the lock, resolved link and loaded guide. Keep user-owned paths,
    avoid instruction edits and verify the host catalog after resync.

For each run record catalog mode, prompt number, identifier opened first,
additional guides read, first mechanism proposed, verified limitation,
unrequested writes and outcome. Use the actual tool reads when available.
A loaded guide can still give a poor answer. Repeat a miss with the guide
provided, then ask for implementation in the same disposable session to
check whether the earlier decision survives the transition.

Guide-only answers measure decisions. Verify commands separately with
installed binaries and disposable fixtures. Check host selection again
after installation, with the full catalog and unrelated skills available.
