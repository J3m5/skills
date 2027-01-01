---
name: gh
description: Use GitHub CLI (gh) to create and administer repositories, manage issues, projects, pull requests, Actions and releases, or wait for PR events, reviews and CI. Skip entirely local Git operations and code reviews.
---

# GitHub

Prefer `gh` for the whole task unless the user specifies another interface.
Use the installed command's `--help` for flags and JSON fields. When the
target is ambiguous, pass the repository URL or `-R [HOST/]OWNER/REPO`
where supported. Use `gh api` for REST and `gh api graphql` for custom queries.

## Choosing the interface

**Create a repository** with `gh repo create OWNER/REPO` and the intended
`--private`, `--public` or `--internal` visibility. For an empty remote
only, stop there. `--source PATH` adds a Git remote and `--push` also
publishes commits. Verify the result with
`gh repo view OWNER/REPO --json nameWithOwner,visibility,isEmpty,url`.

Go directly to `gh` for repository settings, workflow dispatch, release
publishing, projects, discussions and [PR event streams](references/events.md).
See [CLI and connector coverage](references/connector-coverage.md) for
operation-specific commands and partial support.

Consider the Codex connector when requested or when the CLI cannot do the
job. Tools vary by session. Check the schema for the exact action, fields,
host and result limits before calling it. If a connector-only request is
unsupported, explain the gap. Verify the account and target when switching.
Check the result of an uncertain write before retrying.

## Task guides

- [Attachments and issue artifacts](references/attachments.md) for media, versioned documents and partial uploads.
- [CLI pitfalls](references/cli-pitfalls.md) for authentication, implicit writes and incomplete results.
- [PR reviews](references/pull-request-reviews.md) for diff anchors and the [inline comment helper](scripts/post_inline_comment.py).
- [Release verification](references/release-verification.md) for attestations, commit ancestry and backports.

For failing GitHub Actions checks, [inspect_pr_checks.py](scripts/inspect_pr_checks.py)
groups failures by run and extracts log snippets. Pass `--repo /path/to/checkout`
and optionally `--pr NUMBER --json`. A zero exit can include pending checks.
