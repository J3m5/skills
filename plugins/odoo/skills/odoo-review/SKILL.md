---
name: odoo-review
description: Review an Odoo addon diff, PR, snippet or module for regressions across models, views, data, dependencies and upgrades.
---

# Review Odoo changes

Review the supplied scope. For a PR, identify the actual target and head
revisions. For a snippet or saved diff, use the available evidence and state
what depends on unseen context. A review alone leaves files, branches and
remote discussions unchanged.

Check version-sensitive claims against the project's target. Use the
[Odoo 19 notes](../../references/odoo-19.md) or
[Odoo 20 notes](../../references/odoo-20.md). For example, Odoo 19 deprecates
`read_group` but still implements it. Check the expected result shape before
suggesting an alternative.

## Follow the changed contract

- For model changes, check relevant manifests, dependencies and overrides,
  including available OCA or Enterprise consumers. Preserve recordset
  cardinality, return types and transaction behavior. Consider currency
  rounding, company context and repeated execution where relevant.
- For fields, XML IDs and templates, trace consumers such as inherited views,
  domains, reports and JavaScript callers. Check existing databases as well
  as fresh installations when data or schema changes.
- For an [upgrade](../../references/migrations.md), check the actual
  starting version. For [payments](../../references/payments.md) or
  [POS sync](../../references/pos.md), consider lost acknowledgements
  and [concurrent retries](../../references/concurrency.md).
- For a new guard or early return, check work still needed on other records
  and paths. Look for a test that would distinguish the change from the
  previous behavior.

Use the relevant [backend](../odoo-guidelines/SKILL.md),
[web](../odoo-web-guidelines/SKILL.md) or
[security](../odoo-security/SKILL.md) guidance when it helps resolve a
question. Apply [upstream stable policy](../odoo-guidelines/guidelines/stable.md)
only to released upstream branches. Custom addons follow their own release
and migration rules.

Prioritize concrete regressions. Give the location, triggering scenario,
impact and a proportionate correction. Separate optional conventions from
defects. If no actionable issue is supported, say so and identify meaningful
limits on verification.
