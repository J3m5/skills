# Odoo 19

Use the installed Odoo 19 revision, its edition and the project's pinned
dependencies to resolve API questions. If only a checkout is available, check
its release metadata and the project's image or dependency pin. An addon
manifest alone may reflect a migration in progress.

The bundled guidelines adapt Odoo 20 material for Odoo 19. Check these differences
when they affect the task.

- [Module layout](../skills/odoo-guidelines/guidelines/module_structure.md) and [access rights](../skills/odoo-guidelines/guidelines/security.md) use the Odoo 19 model and file names.
- [Controllers](../skills/odoo-guidelines/guidelines/controllers.md) and [ORM](../skills/odoo-guidelines/guidelines/orm.md) follow the route options, constraints and indexes available in the target release.
- [Tests](../skills/odoo-guidelines/guidelines/tests.md) cover default tags, explicit user and company setup, and test discovery.
- [Frontend code](../skills/odoo-web-guidelines/guidelines/javascript.md) depends on the Owl bundle shipped with the target build. Verify the available exports and Hoot helpers there.

Use the [Odoo 19 developer reference](https://www.odoo.com/documentation/19.0/developer/reference.html)
alongside the installed sources. Follow the target repository for review bases,
upgrade requirements and integration tests.
