# Odoo Skills

Install `odoo@j3m5-skills` from the [marketplace](https://github.com/J3m5/skills#install-in-codex).
The four skills ship together so that review can read the addon and web guidelines
from the same revision.

| Skill                                                           | When to use it                                             |
| --------------------------------------------------------------- | ---------------------------------------------------------- |
| [odoo:odoo-guidelines](skills/odoo-guidelines/SKILL.md)         | Addon structure, Python, XML, reports and tests            |
| [odoo:odoo-web-guidelines](skills/odoo-web-guidelines/SKILL.md) | Static assets, JavaScript, Owl and SCSS                    |
| [odoo:odoo-review](skills/odoo-review/SKILL.md)                 | Review a change against its target branch and dependencies |
| [odoo:odoo-security](skills/odoo-security/SKILL.md)             | Odoo access controls and framework conventions             |

To check test discovery in a custom addon, use `$odoo:odoo-guidelines`
in Codex or `/odoo:odoo-guidelines` in [Claude Code](https://github.com/J3m5/skills#install-in-claude-code). The plugin bundles [Odoo 19 adaptations](references/odoo-19.md)
and points to [the upstream skills for Odoo 20](references/odoo-20.md).
Keep business rules, deployment details and the target release in the consuming project.

## Odoo 19 references

- [Addon upgrades](references/migrations.md) covers version ranges, script phases and replay checks.
- [Payment transactions](references/payments.md) follows provider events through refunds and post-processing.
- [Concurrency](references/concurrency.md) covers database conflicts, external effects and race tests.
- [Point of Sale](references/pos.md) connects browser persistence, terminal outcomes and server synchronization.

## Source and updates

Originally adapted from [odoo/odoo, revision `dcc8c0f55ff959cbe9f1ac62fe3f2d9e768a65c4`](https://github.com/odoo/odoo/tree/dcc8c0f55ff959cbe9f1ac62fe3f2d9e768a65c4/skills).
See [COPYRIGHT](COPYRIGHT) and [LICENSE](LICENSE) for the upstream notices and LGPLv3 text.

The [reviewed Odoo 20 snapshot](references/odoo-20.md) tracks upstream
changes separately from the original import. The four skills include
selected adaptations. The upstream `odoo-git` and `odoo-stable-policy` skills
are not installed. Stable branch guidance applies only to upstream contributions.

From the marketplace repository, run `mise run --raw odoo:compare` to
compare upstream skill files with the current 20.0 branch using the
public GitHub API. For a reproducible comparison, pass `-- --ref <full-sha>`.
Add `--check` after the separator to exit 1 on differences. Errors exit 2.
The report includes upstream-only skills. It never writes to the checkout.

Review changes against the target runtime, keep licensing and provenance,
and update the reviewed links together. Run `mise run --raw odoo:test`
and `mise run --raw plugins:test`. Follow the
[authoring guidance](references/authoring.md) for conditional references.
