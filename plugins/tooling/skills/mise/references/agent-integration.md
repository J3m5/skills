# mise and coding agents

## Environment and discovery

The CLI detects agent sessions for presentation. This does not activate
a shell or install tools. A login shell can find shims while a GUI client
cannot. Check the working directory in the actual worktree and compare
`mise which` with the caller. Use `mise exec -- command` for a child that
needs the project environment. Running a shell hook in one subprocess
cannot update later independent subprocesses.

Check whether `mise --help` lists `status` before using it. Versions
2026.12.11 and .12 support `mise status --json`. In .10 the same name can
resolve to a task. Prefer the native summary before trust. It lists variable
names and unloaded configs. Trusted templates can still execute commands.
For a reviewed project, inspect the exit status, checks, errors and hints
from `mise doctor project --json`. Verify the runner version before raising
the minimum version.

`mise skills ls --json` exposes name, source, version and path. A listed
skill may be absent from the agent's available catalog. Respect that host's
discovery policy. An installed file or a link alone does not demonstrate
that the host loaded it. For example, on 2026.12.18 the list included
the builtin mise guide alongside two project path sources. Project
`mise skills sync` did not link the builtin into the project.

Check the catalog in a fresh session. Some hosts show only names and
paths. Compare a natural request with an explicit invocation. Record
which guide was read and which native capability the answer used. A
successful explicit invocation only proves that the guide can be loaded.

## Choose a source

- Mise 2026.12.10 and 2026.12.12 expose a builtin `mise` skill, while
  2026.12.1 lacks it. Inspect the active version's `skills --help`. For
  instance, `skills remove` exists in 2026.12.12 and is absent in 2026.12.10.
  The bundled docs follow the running binary. Check the link target if
  another version has been used with the same data directory.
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

For a release selector, preview `mise skills upgrade --bump --dry-run`.
A normal upgrade refreshes `mise.lock` within the configured selector.
A bump can also rewrite the declaring config.

## Diagnose stale instructions

1. Match the agent's checkout and profile. On 2026.12.18 and .20,
   check the experimental setting first. Disabled `[skills]` declarations
   can be ignored with a warning even if `mise skills ls --json` succeeds.
2. Compare selector, locked commit, listed path and resolved `SKILL.md`.
   An upgrade can leave the old link active. When authorized, sync with
   the same profile to retarget managed links. Check pruning settings
   and leave `--agents-md` off to preserve team instructions.
3. Recheck the target and the enabled path in the host's fresh catalog.
   Verify which file the agent actually reads before changing the guide.

## Sync only the intended scope

`mise skills sync` links project skills. `--global` selects global/system
tools and a home destination. `--dir` is a separate alternative and can
include the active tool set. With 2026.12.12, global sync includes the builtin guide. Project sync
excludes it by default. An explicit `--dir` includes it and selects all skills.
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

Treat `mise skills sync --agents-md` as a separate instruction edit.
It can add a `mise status` hint to `AGENTS.md` or an existing `CLAUDE.md`
when only that file exists. Inspect the diff and existing policy first.
Pruning links leaves the instruction in place. Check collisions even
when sync exits successfully.

## Verify linked worktrees and host discovery

On 2026.12.1, 2026.12.10 and 2026.12.12, syncing a linked worktree first
can leave generated links and ownership metadata untracked. Inspect
`git worktree list`, `git rev-parse --git-path info/exclude` and
`git status --porcelain -uall` in each checkout. For a project where
the dev profile adds Pitchfork, compare `mise skills ls --json` with
`mise -E dev skills ls --json`. A File Task with Usage annotations alone
does not select the standalone Usage tool.

For an authorized sync, first sync the main checkout with the full intended
profile, then each linked checkout with its own profile. Check the target
of each link, its SKILL.md and `git check-ignore -v` for unexpected changes.
An ordinary base sync can retain the dev link. Pruning from base can also
remove the shared Git exclusion that another checkout relies on. Avoid
automatic pruning across profiles. Preserve unrelated paths and investigate
collision warnings even when sync exits successfully.

For Codex App Server, request `skills/list` with the checkout paths in
`cwds` and `forceReload` set to true. Inspect each result's scope, enabled
flag, path and errors. A plugin skill such as `tooling:mise` can coexist
with `mise`. Test explicit invocation separately from discovery. Never
infer automatic selection from a successful directory scan.

## MCP

`mise mcp` serves the selected directory over stdio. Its tools list
commands, run tasks and install tools. The environment resource can
expose real values. For inspection, prefer narrowly scoped CLI output.
Check the working directory and trust policy before enabling an integration.

See [coding agents](https://mise.jdx.dev/agents.html),
[skill resources](https://mise.jdx.dev/dev-tools/packslip-resources.html)
and [MCP](https://mise.jdx.dev/mcp.html).
