# Upgrading an installed addon in Odoo 19

## Decide which state needs to change

Compare a fresh database and the oldest supported installed version.
Identify the records, XML IDs, stored computations and operator choices
that must survive. If normal module data and schema updates already produce
the intended result, a migration script adds no value. A major-version
port can require additional tooling beyond these in-series steps.

## Version and phase

For an ordinary module upgrade from `19.0.1.0.0` to `19.0.1.2.0`, scripts
in `19.0.1.1.0` and `19.0.1.2.0` are eligible. A script added to the
already installed version is skipped. Use the addon's `migrations/` or
`upgrades/` convention, for example
`migrations/19.0.1.2.0/post-10-fill-code.py`, with
`def migrate(cr, version):`. The loader passes the previously installed
version. Scripts within a version and phase sort by filename.

| Phase   | Appropriate work                                                                                                     |
| ------- | -------------------------------------------------------------------------------------------------------------------- |
| `pre-`  | Preserve legacy data or rename a column before the new schema is applied. Avoid assuming the new model is available. |
| `post-` | Backfill records once the updated module, its data and dependencies are available.                                   |
| `end-`  | Resolve cross-module state that requires the rest of the upgrade graph to have loaded.                               |

For a jump over multiple versions, check phase order across the whole
jump. An earlier version's post step cannot supply a later version's pre
step in the same load. A normal fresh install needs its own correct
defaults and initial data.

## Verify the result

On disposable databases, test a clean install and a real upgrade seeded
with both untouched and operator-edited records. Check XML ID continuity,
`noupdate` data, totals, links and duplicates as relevant. For a recomputation,
check the stored result in a fresh environment. Confirm the intended script
ran. A second update at the same version normally skips it. To test replay
safety, exercise the transformation twice on a controlled fixture and
compare the resulting business state.

[Upgrade scripts](https://www.odoo.com/documentation/19.0/developer/reference/upgrades/upgrade_scripts.html)
· [Version selection](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/modules/migration.py#L149-L247)
· [Module loading](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/modules/loading.py#L171-L234)
