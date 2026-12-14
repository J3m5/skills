# mise and coding agents

## Environment and discovery

The CLI detects agent sessions for presentation. This does not activate
a shell or install tools. A login shell can find shims while a GUI client
cannot. Check the working directory in the actual worktree and compare
`mise which` with the caller. Use `mise exec -- command` for a child that
needs the project environment. Running a shell hook in one subprocess
cannot update later independent subprocesses.

`mise skills ls --json` exposes name, source, version and path. A listed
skill may be absent from the agent's available catalog. Respect that host's
discovery policy. An installed file or a link alone does not demonstrate
that the host loaded it.

## Choose a source

- A tool can ship skills via Packslip. For example, hk provides
  `hk-configure` and `hk-debug`. These track the installed tool. Compare
  the version active in the project with any global link.
- Experimental `[skills]` can declare GitHub directories or local `path:`
  sources. `mise skills add` can replace a same-named entry and update
  `mise.lock`. Preview with `--dry-run`. A full commit `ref` remains fixed.
  A `version` selector follows releases. `mise skills upgrade` refreshes
  declared sources, while tool-owned skills advance with their tools.
- A local path links directly to the directory. Edits are visible through
  the link. For GitHub imports, 2026.12.6 supports project patches without
  editing installed copies. Recheck patches against a new upstream commit.

## Sync only the intended scope

`mise skills sync` links project skills. `--global` selects global/system
tools and a home destination. `--dir` is a separate alternative and can
include the active tool set. Neither takes a skill name in 2026.12.6.
Check the full selection first. To expose only one tool from a larger set,
use a temporary isolated config selecting just that installed version,
verify its inventory and point sync at the chosen destination. Avoid pruning
from a partial inventory.

`skills.dirs` takes precedence over `skills.dir`. `skills.global_dirs`
can override the home destinations. With no setting or existing directory,
mise creates `.agents/skills` and a `.claude/skills` alias.
`.mise-skills.json` records owned links. Normal Git checkouts also get
local exclusions. Linked worktrees can require separate attention.
Unrelated directories and user links are preserved on collisions.

Resync after version changes and verify resolved targets in a fresh agent
catalog. `--prune` removes stale managed links. Automatic sync and pruning
are opt-in. Tool resource fetching is independent of link creation.

## MCP

`mise mcp` serves the selected directory over stdio. Its tools list
commands, run tasks and install tools. The environment resource can
expose real values. For inspection, prefer narrowly scoped CLI output.
Check the working directory and trust policy before enabling an integration.

See [coding agents](https://mise.jdx.dev/agents.html),
[skill resources](https://mise.jdx.dev/dev-tools/packslip-resources.html)
and [MCP](https://mise.jdx.dev/mcp.html).
