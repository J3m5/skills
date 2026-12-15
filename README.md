# Agent Skills

This repository publishes reusable Agent Skills through a Codex marketplace.

Skills are self-contained folders with instructions, scripts, and supporting assets that help agents execute recurring tasks consistently.

## Install in Codex

Add the marketplace once, then install either plugin or both.

```bash
codex plugin marketplace add J3m5/skills
codex plugin add engineering-skills@j3m5-skills
codex plugin add odoo-skills@j3m5-skills
```

Open a new Codex session to use the skills. Use `codex plugin marketplace upgrade j3m5-skills` to refresh an existing installation from GitHub.

Version 0.4.0 includes Playwright CLI and Browser Harness. After updating,
remove the former standalone plugins if you previously installed them:

```bash
codex plugin remove playwright-cli@j3m5-skills
codex plugin remove browser-harness@j3m5-skills
```

## Odoo Skills

The [Odoo plugin](plugins/odoo-skills/README.md) groups addon and web guidelines,
code review and access control guidance. It includes Odoo 19 adaptations and
links to the pinned upstream skills for Odoo 20.

## Engineering Skills

[Engineering Skills 0.8.1](plugins/engineering-skills/CHANGELOG.md#081) includes
15 skills. This update clarifies when to use Valibot for type narrowing and parsing.

| Area                             | Skills                                  |
| -------------------------------- | --------------------------------------- |
| Version control                  | `git-core`, `github`, `glab`, `hk`      |
| Documentation and version checks | `documentation-policy`, `doc-grounding` |
| Tooling and authentication       | `mise`, `interactive-authentication`    |
| Automated testing                | `test-engineering`                      |
| TypeScript data validation       | `valibot`                               |
| Continuous integration           | `gitlab-ci-skill`                       |
| Browser automation               | `playwright-cli`, `browser-harness`     |
| Web platform guidance            | `modern-web-guidance`                   |
| Collaboration and publishing     | `write-and-publish`                     |

Browser automation requires the corresponding Playwright CLI or Browser Harness
executable. See the [plugin guide](./plugins/engineering-skills/README.md) for
setup and how to refresh the bundled skills.

See [GitLab CLI and CI](plugins/engineering-skills/README.md#gitlab-cli-and-ci)
to limit discovery to selected GitLab projects.

## Standalone skills

[Browse](standalone/browse/SKILL.md) works with an existing Anomaly Browse
MCP connection. Install it separately on clients that use Browse. Configure
the relay in the client environment. The shared plugin does not include it.

## Package a skill

Add packaged skills under `plugins/<plugin-name>/skills/<skill-name>/`
with a `SKILL.md` and any resources they use. The [marketplace
manifest](./.agents/plugins/marketplace.json) lists the plugin.

## Tooling

These skills rely on [`mise`](https://mise.jdx.dev) to provision the command-line tools they use.
The repository includes a root [`mise.toml`](./mise.toml) so the required toolchain can be installed consistently.
Source code for `mise` is available at <https://github.com/jdx/mise>.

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
