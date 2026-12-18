# Agent Skills

The `j3m5-skills` marketplace contains 12 independently installable plugins.
[Codex](#install-in-codex) and [Claude Code](#install-in-claude-code) load
the same 20 skills. Each plugin has its own version and activation settings. [Browse](standalone/browse/SKILL.md)
remains a standalone skill.

## Plugins

| Plugin                                                          | Skill names                                                                                  |
| --------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| [git](plugins/git/skills/git-core/SKILL.md)                     | `git:git-core`                                                                               |
| [github](plugins/github/skills/gh/SKILL.md)                     | `github:gh`                                                                                  |
| [gitlab](plugins/gitlab/README.md)                              | `gitlab:glab`, `gitlab:gitlab-ci`                                                            |
| [docs](plugins/docs/skills/)                                    | `docs:doc-grounding`, `docs:documentation-policy`                                            |
| [testing](plugins/testing/skills/test-engineering/SKILL.md)     | `testing:test-engineering`                                                                   |
| [auth](plugins/auth/skills/interactive-authentication/SKILL.md) | `auth:interactive-authentication`                                                            |
| [tooling](plugins/tooling/skills/)                              | `tooling:mise`, `tooling:hk`, `tooling:arbitre`                                              |
| [browser](plugins/browser/README.md)                            | `browser:browser-harness`, `browser:playwright-cli`                                          |
| [web](plugins/web/README.md)                                    | `web:modern-web-guidance` (explicit invocation only)                                         |
| [valibot](plugins/valibot/skills/valibot/SKILL.md)              | `valibot:valibot`                                                                            |
| [writing](plugins/writing/skills/write-and-publish/SKILL.md)    | `writing:write-and-publish`                                                                  |
| [odoo](plugins/odoo/README.md)                                  | `odoo:odoo-guidelines`, `odoo:odoo-web-guidelines`, `odoo:odoo-review`, `odoo:odoo-security` |

## Install in Codex

Add the marketplace once per profile, then choose plugins. For an
unpublished checkout, use `mise run --raw plugins:test` to try it in a
temporary profile without changing your installation.

```bash
codex plugin marketplace add J3m5/skills
codex plugin add git@j3m5-skills
codex plugin add gitlab@j3m5-skills
```

For an existing Git marketplace, refresh it with
`codex plugin marketplace upgrade j3m5-skills`. Review the [migration](#migration)
when upgrading from Engineering Skills or Odoo Skills.

From this repository, preview a batch or install the missing plugins from
the configured marketplace. The installer checks all names before the
first install, skips existing plugins even when disabled and stops on
the first CLI failure. Rerun after correcting the error.

```bash
mise run --raw plugins:install -- git docs gitlab
mise run --raw plugins:install -- --apply git docs gitlab
```

## Project activation

Install a plugin once in the profile. To limit it to selected projects,
set its entry in the user profile's `config.toml` to disabled. Edit existing
tables in place to avoid duplicate TOML keys.

```toml
[plugins."gitlab@j3m5-skills"]
enabled = false
```

Enable it in the trusted project's `.codex/config.toml`.

```toml
[plugins."gitlab@j3m5-skills"]
enabled = true
```

Start a new session in that project. Its ordinary subdirectories inherit
the setting. A nested Git repository opened separately has its own
configuration boundary. Codex does not select a plugin based on the remote.
For explicit invocation, use a qualified name such as `$gitlab:glab`.

## Install in Claude Code

Add the marketplace once. From the project root, choose the plugins to enable.
For example, install Git for your user and Odoo only for this checkout.

```bash
claude plugin marketplace add J3m5/skills
claude plugin install git@j3m5-skills
claude plugin install odoo@j3m5-skills --scope local
claude plugin list
```

Local scope writes to `.claude/settings.local.json`. Use `--scope project`
for a shared project setting in `.claude/settings.json`. Leave off the scope
for a user-wide installation. See [Claude Code plugin scopes](https://code.claude.com/docs/en/plugins/install).

In a new session, prefix a name from the table with `/`, for example
`/odoo:odoo-review`. Only `/web:modern-web-guidance` requires explicit
invocation. The other skills are available for automatic selection.
Refresh an existing installation with `claude plugin marketplace update j3m5-skills`
and `claude plugin update git@j3m5-skills` for the plugin concerned.

To try unpublished changes, run `mise run --raw claude:test` from the checkout.
The test uses temporary settings and a local Messages stub. It needs the
Claude Code CLI and no account or API credits.

## Migration

- Select replacements for `engineering-skills` from the [table](#plugins).
  The former GitHub skill becomes `github:gh` and the former GitLab CI skill
  becomes `gitlab:gitlab-ci`. Replace the namespace for the remaining skills.
  The four skills from `odoo-skills` move together to `odoo`.
- Update saved prompts, profile rules, project instructions, plugin settings
  and any pinned paths. Old plugin IDs and individual disable rules do not
  automatically transfer. Check links to old checkout paths **before**
  updating a checkout used for standalone skills.
- Back up the profile and project settings, the marketplace revision and
  any local links. Refresh the marketplace and install the selected plugins.
  Keep the old caches until you have tested the replacement. On Codex CLI
  0.177.3, a retired ID can disappear from `codex plugin list` while its
  skills remain active in new sessions.
- Set the old plugins to `enabled = false` in the profile. Apply project
  overrides and set aside redundant links after checking for local edits.
  Check the actual catalog in a new session at each project root and in
  an unrelated repository. Each skill should appear once where needed.
- To roll back before retiring the caches, disable the new IDs and restore
  the old plugin settings, project overrides and links. Verify the original
  catalog. After accepting the migration, remove retired IDs explicitly
  with `codex plugin remove` using the full `name@marketplace` selector.
  The batch installer never removes plugins or links.

See the [release notes](CHANGELOG.md) for previous changes.

To rehearse the transition, run `mise run --raw plugins:migration-test`
from a clone containing the 0.7.0 and 0.8.1 commits. It creates local Git
origins and temporary profiles and exercises upgrade, rollback and removal.

## Development

The [marketplace manifest](.agents/plugins/marketplace.json) lists each
`plugins/<name>/plugin.json`. Edit those sources and run
`mise run --raw marketplace:sync` to regenerate the
[Claude Code catalog](.claude-plugin/marketplace.json). `mise run --raw fix` also regenerates it. Commit the generated
file with the source change. The normal check fails on drift and leaves
both catalogs untouched. The Claude entries provide the manifest metadata
and point to the same directories. Keep client-specific prompts in
`agents/openai.yaml`. For manual-only skills, pair `allow_implicit_invocation: false`
there with [`disable-model-invocation: true`](https://code.claude.com/docs/en/skills)
in the skill frontmatter. Update the catalog tests when changing the inventory.

Install the repository tools with [mise](https://mise.jdx.dev) and
`mise install`. The plugin tasks use uv to provide PyYAML in isolation.

| Task                                                | Coverage                                                                                                   |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `mise run --raw check`                              | Formatting, Markdown, privacy and marketplace validation                                                   |
| `mise run --raw plugins:check`                      | Manifest consistency, skill names, metadata, references and regression tests                               |
| `mise run --raw plugins:test` (alias `plugin-test`) | Local installation, catalog, explicit invocation and project overrides with Codex CLI and a loopback model |
| `mise run --raw marketplace:sync`                   | Generate Claude Code entries from the shared plugin metadata                                               |
| `mise run --raw claude:test`                        | Strict validation, installed content, scope, discovery and all slash commands with Claude Code             |
| `mise run --raw gitlab-test`                        | GitLab CLI and pipeline validation                                                                         |
| `mise run --raw web-test`                           | Modern Web Guidance CLI                                                                                    |

### Privacy before publication

Run `mise install` and `mise run --raw privacy-install` once per clone
with Python 3.11 or newer. This installs a Git pre-push hook and creates
a private, ignored `.privacy.local.toml`. Existing custom hooks are preserved.
Add case-insensitive literal substrings for private names and endpoints.
Use identifiers only. Never put passwords or keys in this file.

```toml
literals = ["sample-workstation", "team.example.invalid"]
```

Run `mise run --raw privacy-check` to check tracked and non-ignored new
files in the working tree. The main check also runs `privacy-test` against
temporary local Git repositories. [Betterleaks](https://github.com/betterleaks/betterleaks)
scans locally without live credential validation. Additional checks cover
home paths, email addresses, private IPv4 addresses and internal DNS names.
Diagnostics omit matching values.

The hook checks outgoing objects, including intermediate commits, file names
and annotated tags. For new branches it uses the destination's remote-tracking
refs when available. Keep these refs current. A new remote without known
history triggers a full history check. Fix findings in every affected
unpublished commit. A later deletion leaves the earlier version in history.

The hook applies to pushes from the configured clone. Other clones, direct
uploads and the contents of images require separate review.

### Markdown checks

Run `mise install` to provision the project tools, then `mise run --raw docs-check`
for an offline check of Markdown structure, relative links and anchors. This
also runs as part of `mise run --raw check`.

[rumdl](https://rumdl.dev/) reads the working tree, including new files outside
Git's ignore rules. [Its configuration](.rumdl.toml) excludes bundled upstream
material and leaves line wrapping and list spacing to Oxfmt. The check never
rewrites Markdown. Keep the upstream exclusions aligned with
[Oxfmt](.oxfmtrc.json) when adding imported material.

## License

See the license information provided in each skill directory when applicable.
