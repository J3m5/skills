# Concurrent operations and retries in Odoo 19

## Protect the business invariant

State the permitted outcome for independent operations. For the last
available unit, check which native reservation or allocation is authoritative
and whether backorders are allowed. For repeated notifications, identify
the operation that may be applied only once. Two equal amounts can represent
different legitimate operations.

A search followed by a create leaves a race between workers. Prefer the
native business operation and an enforceable database invariant where one
exists. A unique constraint can protect a stable, correctly scoped identity.
For competing updates, identify the shared record and the atomic decision
that guards it. An in-browser mutex only coordinates that client.

## Account for rollback and replay

Odoo 19 uses [repeatable read](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/sql_db.py#L368-L376).
A savepoint isolates a local failure within the same transaction. It
does not refresh the transaction snapshot. Keep commits at the transaction
owner. For a serialization conflict, retry the complete decision in a new
transaction. The [service retry wrapper](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/service/model.py#L160-L239)
can replay the callable after certain conflicts. Verify whether the actual
entry point uses it. Treat uniqueness violations according to their cause.

An external request can succeed even if the local transaction rolls back.
Use a stable operation identity that survives retries and restarts. Where
supported, pass it as the provider's idempotency key. A durable work record
committed with the business change can defer dispatch. A post-commit callback
alone can be lost on process exit. Reconcile ambiguous outcomes before
resending. Bound retries and surface unresolved cases for review.

## Reproduce the race

Use a disposable database with committed synthetic setup visible to two
independent cursors and environments. Coordinate the critical overlap with
a barrier and bounded waits. Collect exceptions from both workers. Check
the committed outcome in a third, fresh environment. Two savepoints on a
single test cursor cannot establish concurrent behavior.

For a replay test, simulate the remote acceptance followed by a local
failure. Verify one effective remote operation and one durable business
result after recovery. Also test a second valid operation with a distinct
identity. A passing serial duplicate test alone leaves the race untested.

[PostgreSQL serialization failures](https://www.postgresql.org/docs/17/mvcc-serialization-failure-handling.html)
· [Odoo transaction ownership](../skills/odoo-guidelines/guidelines/orm.md#transactions-and-exceptions)
