# Access rights

**Odoo 19.** Do not use Odoo 20's unified
`ir.access` model or `security/ir.access.csv` format.

- Model CRUD permissions use `ir.model.access`, usually declared in
  `security/ir.model.access.csv` with columns
  `id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink`.
  Each `perm_*` is a boolean. ACLs grant access, not restrictions.
  An empty group grants to all users, including public/portal.
- Row-level restrictions use `ir.rule` XML records with `model_id`,
  `domain_force`, `groups`, and operation flags `perm_read`,
  `perm_write`, `perm_create`, `perm_unlink`. Rule flags determine when
  to check a rule; **they do not grant CRUD permissions**.
  With the ACL granted, an operation with no applicable record rule
  passes the rule layer. For example, `perm_write=False` on a rule
  excludes that rule from write checks.
- Global record rules (without groups) intersect. Applicable group rules
  combine by union, subject to global rules. Multiple global rules may
  unintentionally deny all records; group rules may broaden access relative
  to other group rules.
- For multi-company models, verify `company_id` / `company_ids` domains
  and `check_company` where applicable, using normal users rather than sudo.
- A hidden UI action or view domain is not an access-control check. Test
  the actual ORM/RPC path and all relevant CRUD operations.

For auditing `sudo()`, SQL and public methods, see
[privileged operations](../../odoo-security/references/permissions.md) and
[data handling](../../odoo-security/references/data.md). Official
[Odoo 19 security reference](https://www.odoo.com/documentation/19.0/developer/reference/backend/security.html).
