---
name: odoo-security
description: Assess Odoo addon permissions, data exposure and trust boundaries. Use for a focused safety question or a requested security audit.
---

# Odoo addon security

For a focused question, follow the operation in question. Identify the caller,
the records and fields involved, the effective user and companies, and the
effect the caller should be allowed to produce. A question about one rule
can often be answered from the supplied ACLs and rules alone. State which
assumptions change the answer.

Use [Odoo 19](../../references/odoo-19.md) or
[Odoo 20](../../references/odoo-20.md) for version-sensitive details.
The bundled access model targets 19. Check actual dependencies and relevant
overrides before extrapolating from a framework default.

## Choose the relevant checks

- [Access rights](../odoo-guidelines/guidelines/security.md) explains the
  interaction between model permissions, operation flags, group membership,
  record rules and companies. Check the specific operation being requested.
- [Field visibility and privileged operations](references/permissions.md)
  covers related fields, creation defaults, RPC exposure and changes of
  execution context. Distinguish the caller's access from what the ORM
  computes internally.
- [Controllers](../odoo-guidelines/guidelines/controllers.md) and
  [data handling](references/data.md) cover HTTP requests, queries, rendering,
  dynamic input, files and secrets.
- For [payment callbacks](../../references/payments.md), check provider
  identity, transaction binding and [repeated delivery](../../references/concurrency.md).
- For a full audit, use the [coverage checklist](references/audit.md) to
  account for the requested modules and entry points. Identify any missing
  dependencies or checks that could change the conclusion.

## Evidence

A privileged operation or missing comment is a reason to inspect intent.
Base findings on the actual permission or data-flow difference. Distinguish
a confirmed issue from an assumption or a maintainability suggestion.
For a finding, give the location, affected role, impact and narrowest
correction. Prefer a regression check using representative non-admin users
in an isolated test database, with both an allowed and a denied case.
