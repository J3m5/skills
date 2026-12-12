# Odoo Skills

Install `odoo-skills@j3m5-skills` from the [marketplace](https://github.com/J3m5/skills#install-in-codex).
The four skills ship together so that review can read the addon and web guidelines
from the same revision. The plugin works independently of Engineering Skills.

| Skill                                                                  | When to use it                                             |
| ---------------------------------------------------------------------- | ---------------------------------------------------------- |
| [odoo-skills:odoo-guidelines](skills/odoo-guidelines/SKILL.md)         | Addon structure, Python, XML, reports and tests            |
| [odoo-skills:odoo-web-guidelines](skills/odoo-web-guidelines/SKILL.md) | Static assets, JavaScript, Owl and SCSS                    |
| [odoo-skills:odoo-review](skills/odoo-review/SKILL.md)                 | Review a change against its target branch and dependencies |
| [odoo-skills:odoo-security](skills/odoo-security/SKILL.md)             | Odoo access controls and framework conventions             |

For example, ask Codex to use `$odoo-skills:odoo-guidelines` to check test
discovery in a custom addon. The plugin bundles [Odoo 19 adaptations](references/odoo-19.md)
and points to [the upstream skills for Odoo 20](references/odoo-20.md).
Keep business rules, deployment details and the target release in the consuming project.

## Source and updates

Adapted on 2026-12-12 from [odoo/odoo, revision `dcc8c0f55ff959cbe9f1ac62fe3f2d9e768a65c4`](https://github.com/odoo/odoo/tree/dcc8c0f55ff959cbe9f1ac62fe3f2d9e768a65c4/skills).
See [COPYRIGHT](COPYRIGHT) and [LICENSE](LICENSE) for the upstream notices and LGPLv3 text.
The upstream `odoo-git` workflow applies to Odoo's own repositories and is excluded here.

When updating, compare the pinned revision with the candidate under `skills/`.
Review the version differences above, the four entry points, the custom addon
exceptions in the review and stable branch guides, and the sibling references.
Keep both authoring guides. Validate the links and skill metadata, run the
repository checks, then test discovery in an isolated Codex profile before
updating the published plugin version.
