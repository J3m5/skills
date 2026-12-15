---
name: glab
description: Work with GitLab merge requests, discussions, issues and API endpoints using the GitLab CLI.
---

# GitLab CLI

In nested checkouts or forks, verify the target remote and host. Where
supported, `--repo` accepts a full project URL. For `glab api`, pair
`--hostname` with a project ID or URL-encoded project path in the endpoint.

`glab mr create --fill` pushes the branch by default. For an already
published branch, use `--push=false` to create the MR without pushing again.

Adding fields to `glab api` defaults to POST. For read-only queries with
fields, specify `--method GET`. Use `--raw-field` for literal strings.
`--field` converts types and can read files via `@path`.

Check the installed command's `--help` for flags. For additional examples,
look up the relevant section of `glab skills get glab`.
