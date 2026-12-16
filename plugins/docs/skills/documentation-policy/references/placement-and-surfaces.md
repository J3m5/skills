# Where guidance belongs

## Ownership and audience

A tracked workspace can coordinate multiple independent checkouts. Verify
the relevant Git roots and where each audience gets its documentation.
A remote, ignore rule or directory name is only a clue. Untracked files
may be intended for sharing, and a local repository may hold durable notes.

Keep local composition and cross-repository sequencing in the workspace.
For example, the workspace guide might explain how to start two services
together. Each service owns its setup instructions, and the API provider
owns the integration contract. Link across those boundaries when the
intended readers can follow the links.

A local exclusion may be sufficient for workspace-only material. Changes
to a shared ignore file affect other contributors.

## Choosing a home

Choose by audience, scope and cost of divergence. These roles can coexist.

| Reader's need                       | Suitable home                                                    |
| ----------------------------------- | ---------------------------------------------------------------- |
| Start using the project             | Root README with links to maintained guides                      |
| Understand a subsystem              | Local README or scoped guide                                     |
| Understand a workaround             | Nearby comment with rationale and removal condition              |
| Understand a durable choice         | Design note or existing decision record                          |
| Author or operate an interface      | [Human reference and executable checks](observable-contracts.md) |
| Repeat an occasional agent workflow | A skill or linked procedure                                      |
| Coordinate work in progress         | Conversation, issue or active plan                               |

Prefer an existing home when it serves the reader. Keep durable conclusions
and sources close to the claims they support. After a migration, ensure
the completed plan is not the only explanation of current behavior. Retain
logs and inventories separately only when a consumer needs them.

## Agent instructions

Estimate the cost of loading a rule on every task in its scope. Keep
the minimum decision-changing constraint visible and link to details.
Distinguish requirements from preferences, especially for approval and CI.
Avoid promoting a one-off workaround into a permanent rule.

Use a root `AGENTS.md` as the shared source for Codex and Claude Code.
A repository with only shared rules needs no extra file on recent clients.
Check the directories people actually launch from, including nested projects.

- [Codex](https://developers.openai.com/codex/guides/agents-md/) walks from
  the project root to the working directory. In each directory, a nonempty
  `AGENTS.override.md` takes precedence over `AGENTS.md`.
- [Claude Code](https://code.claude.com/docs/en/memory#agentsmd) supports
  `AGENTS.md` directly from 2.1.277 with its built-in plugin enabled.
  By default, any `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`
  in the working directory or an ancestor switches the entire startup
  chain to Claude files. User settings in `~/.claude/CLAUDE.md` and
  `.claude/rules/` do not trigger this switch. Claude ignores
  `AGENTS.override.md`. Nested instructions can load as files are read.

For Claude-specific additions, prefer a scoped rule under `.claude/rules/`.
If the project needs a `CLAUDE.md`, import the shared file with
`@AGENTS.md` in the same directory. Check for existing imports first.
The user option `claude-md-and-agents-md` also loads both, but a repository
cannot assume that setting. Verify the effective instructions before
removing a compatibility import used by older clients.
