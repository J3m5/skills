# Tooling discovery evaluation

Use synthetic projects. Compare a baseline and candidate in separate fresh
sessions with the same model, settings and tools. Expose only the skill
names and descriptions initially. Allow the agent to read the selected
skills and their local references. Give it one prompt at a time, without
the case title, expected results or other cases. Ask for the selected
guides, proposed approach, limits and a counterexample test. Require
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

Guide-only answers measure decisions. Verify commands separately with
installed binaries and disposable fixtures. Check host selection again
after installation, with the full catalog and unrelated skills available.
