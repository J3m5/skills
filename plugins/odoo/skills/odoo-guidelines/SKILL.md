---
name: odoo-guidelines
description: Develop and troubleshoot Odoo addon models, ORM behavior, controllers, XML, migrations, payments, POS sync and Python tests.
---

# Odoo addon development

Use the project's target version, installed modules and dependency pins.
A manifest may be mid-migration. Check the [19 adaptations](../../references/odoo-19.md)
or [20 upstream references](../../references/odoo-20.md) when the answer
depends on the release. Separate framework requirements from local style.
Use [stable rules](guidelines/stable.md) only for upstream contributions.

## Choose a reference by the change

- [Module layout](guidelines/module_structure.md) and [manifest](guidelines/manifest.md)
  for ownership, dependency order, data and asset bundles.
- [Python](guidelines/python.md) for model naming, imports and translatable
  literals. Follow the repository's formatter and [comment conventions](guidelines/comments.md).
- [ORM](guidelines/orm.md) for recordsets, domains, context, constraints,
  computed values, ordering, overrides and transactions. Check the input
  cardinality and return contract of an existing method before extending it.
- [Fields](guidelines/fields.md) and [performance](guidelines/performance.md)
  for relations, indexes, query counts and batch operations.
- [Controllers](guidelines/controllers.md) and [access rights](guidelines/security.md)
  for routes, ACLs, record rules and company boundaries.
- [XML](guidelines/xml.md) and [QWeb reports](guidelines/reports.md) for
  server views, inheritance targets, actions and data updates. For Owl
  components and browser tests, see [web guidance](../odoo-web-guidelines/SKILL.md).
- [Migrations](../../references/migrations.md) for version selection,
  upgrade phases and preserving existing data.
- [Payments](../../references/payments.md) for transaction processing and
  refunds, [POS](../../references/pos.md) for offline orders and terminals.
- [Concurrency](../../references/concurrency.md) for overlapping requests,
  reservations and replay after rollback.
- [Python tests](guidelines/tests.md) for test discovery, tags, users,
  companies and tour execution.

When verifying a change, consider the database state it affects. A clean
install can miss a broken upgrade, an existing XML ID or a stored value
that needs recomputation. Use isolated fixtures for install and upgrade
tests. Confirm the intended cases actually ran.

For maintenance of these guides, see [authoring guidance](../../references/authoring.md).
