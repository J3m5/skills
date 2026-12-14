---
name: github
description: Work with GitHub issues, pull requests, Actions, releases and other GitHub-hosted data using gh. Skip Git operations and code reviews that are entirely local.
---

# GitHub

Prefer `gh` over the connector or browser when it fits the request.
The installed command's `--help` shows available flags and JSON fields.
Use `gh api` directly when useful.

- [Attachments](references/attachments.md) for `--attach`, repository permissions and partial uploads.
- [CLI pitfalls](references/cli-pitfalls.md) for implicit writes and incomplete results.
- [PR reviews](references/pull-request-reviews.md) for diff anchors and the [inline comment helper](scripts/post_inline_comment.py).
- [Release verification](references/release-verification.md) for commit ancestry and backports.

For failing GitHub Actions checks, [inspect_pr_checks.py](scripts/inspect_pr_checks.py)
groups failures by run and extracts log snippets. Pass `--repo /path/to/checkout`
and optionally `--pr NUMBER --json`. A zero exit can include pending checks.
