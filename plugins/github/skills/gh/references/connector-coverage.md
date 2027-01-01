# Choose between gh and the Codex GitHub connector

Use the section for the requested operation. These boundaries describe
the tools exposed during review. A newer tool can cover a gap if its
schema supports the entire request.

## Repositories, branches and access

- The connector can find repositories, read metadata and create files,
  commits and branches **inside an existing repository**. For a new one,
  use [gh repo create](../SKILL.md#choosing-the-interface). Use `--template OWNER/TEMPLATE`
  for a template or `--clone` for a local copy. With `--source PATH`, check
  for an existing `origin` and use `--remote NAME` to choose another name.
  From a bare repository `--push` mirrors all refs. If a push fails, inspect
  the GitHub repository and local remotes before resuming.
- Use `gh repo clone`, `fork`, `sync` or `set-default` for checkout and
  remote operations. Forking can rearrange remotes. Specify the sync
  destination and source. `sync --force` hard-resets the destination branch.
- Use `gh repo edit` for visibility, topics, default branch, merge options
  and features. Use `gh repo rename`, `archive`, `unarchive` or `delete` for
  lifecycle changes. Renaming preserves ownership. For ownership changes,
  use `gh api` with the repository transfer endpoint. Check
  [destructive effects](cli-pitfalls.md#implicit-writes).
- Use `gh repo autolink`, `gh repo deploy-key`, `gh repo license` and
  `gh repo gitignore` for their respective settings or templates.
  For branch deletion or renaming, tag management and ref operations
  beyond branch creation or updates, use `gh api`.
- Reading memberships, collaborator permissions or rulesets does not
  grant administrative access. Use `gh ruleset check BRANCH` for applicable
  rules and `gh api` for ruleset changes, branch protection, collaborators,
  team access, invitations, organization settings and webhooks.

## Issues, projects and discussions

- Use `gh label` to create, edit, clone or delete label definitions.
  The connector can apply existing labels. Its issue update tool replaces
  the entire label or assignee list when supplied. Prefer the additive
  tools for additions.
- The connector can set an issue milestone. Clear it with
  `gh issue edit N --remove-milestone`. Use `gh pr edit` for PR milestones
  and `gh api` to manage milestone definitions.
- Use `gh issue create` with `--type`, `--parent`, `--blocked-by` or
  `--blocking` and `gh issue edit` with `--add-sub-issue`, `--add-blocked-by`
  or `--add-blocking` for relationships. Check the corresponding removal
  flags. To close N as a duplicate of M, use `gh issue close N --duplicate-of M`.
- Use `gh issue pin`, `unpin`, `transfer`, `delete` or `develop` for linked
  branches and issue lifecycle operations. Use `gh issue comment` for
  ordinary issues when a connector comment tool specifies PRs only.
  Use `gh api` for deletion by comment ID and reactions on unsupported targets.
- Use `gh project` for items, fields, metadata and links to repositories
  or teams. Use `gh discussion` for conversations and replies and `gh issue artifact`
  for [versioned documents](attachments.md#work-with-versioned-issue-documents).

## Pull requests and reviews

The connector supports common PR edits, draft transitions, reviewer
requests, submitted reviews, thread resolution, merging and enabling
auto-merge. Use the CLI for the following operations.

- Inspect with `gh pr diff`. Use `gh pr checkout N --worktree PATH` for
  an isolated checkout, `gh pr update-branch` to incorporate the base and
  `gh pr revert` to open a revert PR.
- Use `gh pr merge --disable-auto` to turn off auto-merge. On a branch
  with a merge queue, check the resulting state before reporting a merge.
  `--delete-branch` on merge or close can remove both local and remote branches.
- Use [pending reviews](pull-request-reviews.md) to stage comments on
  GitHub before submission. For [media uploads](attachments.md), use
  `--attach`. The connector's attachment download tool only retrieves files.
- Use `gh pr checks --required` for required checks. A combined commit
  status can omit check runs. For changes over time, follow the
  [event guide](events.md).

## Actions and releases

- Use `gh workflow list --all` to include disabled workflows. Change state
  with `gh workflow enable` or `disable`. Dispatch with `gh workflow run FILE --ref REF`.
  Keep the returned run URL. If absent, compare the ref, SHA and time
  before acting on a run. Flag ambiguous matches.

  ```sh
  gh run list -R OWNER/REPO --workflow FILE --event workflow_dispatch \
    --json databaseId,url,headBranch,headSha,createdAt
  ```

- The connector can retry a job or failed jobs. Use `gh run rerun RUN_ID`
  for a full retry or add `--failed` for failed jobs. For one job, pass
  its `databaseId` from `gh run view RUN_ID --json jobs` to `gh run rerun --job`.
  Use `gh run cancel`, `delete` or `watch` for run control.
- Job logs and artifact ZIP downloads have dedicated tools. The run jobs
  and artifacts tools return the first page. With the connector alone,
  page through supported run subresources via `github_fetch`. Use
  `gh run view RUN_ID --attempt N` for a specific attempt and
  `gh run download RUN_ID --dir PATH` for local extraction. For all pages
  and jobs across attempts, use the [jobs](https://docs.github.com/en/rest/actions/workflow-jobs)
  and [artifacts](https://docs.github.com/en/rest/actions/artifacts) endpoints.

  ```sh
  gh api --paginate 'repos/OWNER/REPO/actions/runs/RUN_ID/jobs?filter=all' --jq '.jobs[]'
  gh api --paginate repos/OWNER/REPO/actions/runs/RUN_ID/artifacts --jq '.artifacts[]'
  ```

- Use `gh cache`, `gh variable` and `gh secret` for Actions configuration.
  Set the repository, environment or organization explicitly. Supply secret
  values through protected input. Use `gh api` for environments, deployment
  approvals, artifact deletion and Actions permissions.
- Release metadata can be read via the connector. Use `gh release` to create,
  edit, publish or delete releases and to upload, download or delete assets.
  `upload --clobber` deletes the old asset before uploading. For provenance,
  use [release verification](release-verification.md) or `gh attestation`.

## Search, APIs and other tools

- For exact filters, ranked issue search, or larger result sets use
  `gh search` and check [result limits](cli-pitfalls.md#incomplete-results).
  Use `gh repo read-file FILE --ref REF --output PATH` to save a file locally.
  Use `gh status` for cross-repository activity and the notifications API
  for inbox state.
- `github_fetch` accepts selected GitHub.com GET routes. It cannot issue
  writes, arbitrary GraphQL, or stream binary responses. Use `gh api`
  for other documented endpoints such as Pages, packages, deployments and
  security alerts. For Enterprise hosts use `gh api --hostname HOST`.
  Check host support and permissions for the actual route.
- Use `gh gist`, `gh codespace`, `gh agent-task` or `gh copilot` for their
  respective services. Use `gh ssh-key` and `gh gpg-key` for account keys
  and `gh skill` to discover, install, update or publish skills.
  Local authentication, configuration, aliases, browser links, completions,
  extensions and CLI previews belong to the installed CLI.
