# Field visibility and privileged operations

## Related fields and secrets

In Odoo 19, field groups normally limit discovery, explicit reads and writes.
`fields.NO_ACCESS` also excludes ordinary administrators. The standard
`_has_field_access` handles superuser mode before checking that sentinel.
Check how privileged computations and serialization use the value.

A related field normally computes with elevated rights and inherits the
source field's groups unless redefined. Inspect the final field definition,
including inherited attributes, `compute_sudo`, storage and inverse behavior.
A computed value and the right to read its source are separate questions.
Check who may set the relation, which source records can be linked and who
can see the result. For attachments, retain the framework's document access
checks. Choose the narrowest field exposure and computation context that
preserve the intended business operation.

## Record creation and updates

Compare the effective values with the business invariant. During creation,
Odoo 19's `_prepare_create_values` fills defaults and precomputed values.
A check limited to the caller's initial dictionary may miss values supplied
by context, `default_get` or model defaults. Cover explicit and defaulted
values, including legitimate defaults and batch creation. Choose an enforcement
point that sees the required values across all supported creation paths.
Check transaction boundaries when validation occurs after an ORM operation.

For relational updates, consider the operations on the related model,
including those represented by x2many commands. Preserve company consistency.

## Methods and context

For RPC exposure, check the deployed public-method guard. In 19, a leading
underscore, class or static method, or `@api.private` on a method in the
inheritance chain can exclude it. A callable method still needs business
authorization. CRUD checks alone cannot express every workflow transition.

For `sudo()`, `with_user()` and `with_company()`, compare rights before,
during and after the operation. Limit the elevated scope to the necessary
records, fields and actions. Validate input and return only the intended
data in the caller's context. Document non-obvious reasons for elevation.

[Odoo 19 field access](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/orm/models.py#L3374-L3388)
and [related fields](https://www.odoo.com/documentation/19.0/developer/reference/backend/orm.html#related-fields).
