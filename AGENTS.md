# Repository Guidelines

## Project Structure & Module Organization

This repository publishes independently versioned plugins in the
[Codex marketplace](.agents/plugins/marketplace.json). Keep plugin names,
their local paths and the [inventory](README.md#plugins) aligned. Each
skill belongs under `plugins/<plugin-name>/skills/<skill-name>/`. Preserve
the [browser](plugins/browser/README.md), [GitLab](plugins/gitlab/README.md)
and [Odoo](plugins/odoo/README.md) source and licensing instructions.

Repository tree:

```text
.
├── .agents/plugins/marketplace.json
├── AGENTS.md
├── README.md
├── mise.toml
├── .oxfmtrc.json
├── .gitignore
├── scripts/  # publication checks and tests
├── standalone/  # optional skills installed independently
├── plugins/
│   └── <plugin-name>/  # plugin.json, skills and supporting files
├── docs/
│   └── agentsskills/   # local upstream reference clone, ignored by Git
└── backup/
```

`backup/` is intentionally local-only and ignored by Git. Do not place publishable skill content there.
Treat every tracked file, including tests and examples, as public. Use
synthetic fixtures and reserved example domains. Keep personal preferences,
account details, machine names, private endpoints, installation paths and
deployment settings in local configuration outside the repository.

Only packages listed in the marketplace manifest are offered for installation through Codex.

## Build, Test, and Development Commands

Install the documented CLI tools with:

```bash
mise install
```

Run the main repo checks with:

```bash
mise run --raw check
```

Apply repo formatting and auto-fixes with:

```bash
mise run --raw fix
```

Check the working tree before and after changes:

```bash
git status
```

Always run `mise` tasks with `mise run --raw <task>` in this repository. Do not use plain `mise run <task>`, because it can leave lingering background terminals in this environment.

Run skill-specific commands from the relevant skill directory when examples in `SKILL.md` use relative paths.

## Coding Style & Naming Conventions

Use Markdown for documentation and keep instructions concise, imperative, and task-focused. Prefer ASCII unless the file already uses another language or character set. Name skills with kebab-case directories such as `doc-grounding`. Keep supporting paths predictable: `agents/openai.yaml`, `assets/templates/`, `references/`.

Repository formatting is managed by `oxfmt` and Python formatting by `ruff format`. When adding tooling, declare it in `mise.toml`; use `node = "lts"` and `pnpm = "latest"` for npm-backed `mise` tools, and prefer `latest` unless the repository intentionally pins otherwise.
Keep this `AGENTS.md` in sync with the actual repository state and with durable user preferences, recommendations, and workflow instructions that should continue to guide future work in this repo.

## Testing Guidelines

Run `mise run --raw hooks:install` once per trusted clone. Keep one
independently selectable capability per `hk/*.pkl` file. Use the typed
[fragment interface](hk/lib/Capability.pkl) and check existing builtins
before writing commands. Preserve upstream files on explicit fixes.
Read the [pre-push trust boundary](README.md#git-hooks) before sending refs. Keep private patterns in the ignored `.privacy.local.toml`. Use
synthetic data for regression tests. Follow the [privacy guide](README.md#privacy-before-publication).

Validate changes by:

- running `mise run --raw check` (includes hk checks and marketplace tests)
- regenerating `.claude-plugin/marketplace.json` with `mise run --raw marketplace:sync` after changing the inventory or plugin metadata
- running `mise run --raw plugin-test` and `mise run --raw claude:test` after packaging changes in isolated profiles
- using `mise run --raw docs-check` for focused Markdown checks (included in `check`), with upstream exclusions kept in sync across `.rumdl.toml`, `hk/rumdl.pkl`, `typos.toml` and `.oxfmtrc.json`
- verifying referenced commands still match the documented toolchain
- running a minimal skill workflow when changing templates or command examples
- for tooling discovery changes, compare the [tooling scenarios](scripts/tooling-scenarios.md) in independent sessions
- before adding provisioning, scaffolding or orchestration code, check
  the [mise capability map](plugins/tooling/skills/mise/SKILL.md), existing
  owners and the installed mise guide. Look for existing steps that mise
  can replace as well. Migrate those in scope, preserve the caller's
  workflow and verify it before removing redundant code. Demonstrate
  any remaining gap on a disposable fixture when feasible.
- for Odoo changes, replay the [Odoo scenarios](scripts/odoo-scenarios.md) and
  use `mise run --raw odoo:compare` to check upstream drift before changing pins
- running the affected skill's tests and an installed skill validator when available

Use the [evaluation protocol](docs/tooling-evaluation.md) for live tooling trials. Keep them out of offline checks and use independent blind review before comparing arms.

Use the [shared fixture controls](docs/tooling-runners.md#shared-controls) for runner comparisons. Keep the P0 text-only case separate from the file edit.

## Commit & Pull Request Guidelines

Use the Conventional Commits spec for all new commits, for example `feat: add new skill` or `docs: add repository guidelines`. Keep commits scoped to one logical change when possible.

Pull requests should explain what changed, why it changed, and any manual verification performed. Include rendered output notes or screenshots only when changing templates or visual report assets.

See the [tooling maintenance guide](docs/tooling-maintenance.md) for official skill coverage and upstream reviews.
