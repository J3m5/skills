# mise and coding agents

## Environment and discovery

Use the host's enabled skill catalog. The built-in `mise` guide covers
commands and syntax. Use `tooling:mise` for migration choices and integration
failures. The official Codex plugin points to that same built-in guide.
It does not inject a project's environment into Codex shell commands.

When discovery is incomplete and host policy allows it, run
`mise --cd / skills ls --json` with a trusted binary. Match both name and
provider to `mise`, check the version against `mise --version` and use the
reported `SKILL.md` and adjacent `docs/index.md`. A global skill can shadow
the built-in one. Respect disabled skills. If the guide is unavailable,
use nested help outside the project. See the [official agent guide](https://mise.jdx.dev/agents/shells.html).

After the [trust checks](trust.md), compare `mise which` with the executable
the actual caller resolves in the same directory. Prefer an existing
`mise run` task or use `mise exec -- COMMAND` when shell activation is missing.
A shell hook in one subprocess cannot update later independent subprocesses.

## Choose a source

Use the bundled skills documentation for installation, selectors and upgrades.
Tool-owned guides follow the selected tool. For declared skills, check the
lock and any local patches. A path source reflects local edits immediately.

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
