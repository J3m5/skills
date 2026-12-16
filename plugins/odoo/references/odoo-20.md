# Odoo 20

For a target on 20.0, use the matching 20.0 source and the original guidance
below for version-dependent rules. The bundled copies contain Odoo 19
adaptations. In particular, recheck module layout, controller options, ORM
declarations, test tags and Owl exports before using a bundled example.

| Task                       | Pinned upstream skill                                                                                                   |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Python, XML and tests      | [Addon guidelines](https://github.com/odoo/odoo/tree/a7b7519cc3f28da9fa18b3d43b8f42ae21ae2903/skills/odoo-guidelines)   |
| JavaScript, Owl and styles | [Web guidelines](https://github.com/odoo/odoo/tree/a7b7519cc3f28da9fa18b3d43b8f42ae21ae2903/skills/odoo-web-guidelines) |
| Review                     | [Review](https://github.com/odoo/odoo/tree/a7b7519cc3f28da9fa18b3d43b8f42ae21ae2903/skills/odoo-review)                 |
| Access controls            | [Security](https://github.com/odoo/odoo/tree/a7b7519cc3f28da9fa18b3d43b8f42ae21ae2903/skills/odoo-security)             |

For released upstream branches, consult the
[stable policy](https://github.com/odoo/odoo/tree/a7b7519cc3f28da9fa18b3d43b8f42ae21ae2903/skills/odoo-stable-policy).
For web work, confirm the Owl major version before adopting hooks from
these guides. Keep the 19.0 ACL and record rule model separate from
the unified access model in 20.0.

If the target revision differs from this snapshot, compare with the matching
source under `skills/` in that checkout. Keep the project's review base and
dependency rules for custom addons. Report any version-specific detail you
could not verify.
