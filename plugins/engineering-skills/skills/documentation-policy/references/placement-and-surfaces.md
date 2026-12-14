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

For Codex, check [instruction discovery](https://developers.openai.com/codex/guides/agents-md/)
from typical launch directories. The project chain runs from root to working
directory. A nonempty `AGENTS.override.md` takes precedence over its sibling
`AGENTS.md`. A nested rule can refine an inherited rule without repeating it.
