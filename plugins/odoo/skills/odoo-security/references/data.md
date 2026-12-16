# Data handling in Odoo 19

## Requests

Match route authentication, HTTP methods and business permissions to the
operation. Keep state changes off GET. Protect session-backed HTTP forms
with CSRF tokens, including `request.csrf_token()` in QWeb POST forms.
Check the dispatcher and caller authentication for JSON endpoints and the
independent authenticity check for external webhooks. Content type alone
does not establish the caller's rights. Map accepted request fields explicitly.

## Queries

Prefer the ORM for access checks, active records, translations and cache
consistency. Compose validated filters with `fields.Domain`. Check the
allowed fields, operators and relational paths independently of composition.

For necessary SQL, bind values and select identifiers from trusted choices.
Review the effective row and field permissions, flush requirements and
cache invalidation. Parameter binding alone cannot preserve ORM access rules.

## HTML

Render plain strings with `t-out`. Server QWeb 19 still processes legacy
`t-esc` and `t-raw`. The latter and values already marked as HTML need
special attention. For intentional HTML, format escaped data into trusted
literal markup. Sanitize permitted rich HTML according to its destination.

In Owl, prefer template rendering. For imperative DOM updates, Odoo 19's
[`setElementContent`](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/web/static/src/core/utils/html.js#L246-L260)
from `@web/core/utils/html` uses text for plain strings and HTML for marked
content. `htmlJoin` combines fragments. Check where content acquired its
markup status, including translated strings.

## Dynamic inputs and resources

- Validate dynamic field names and use record field access. Keep model
  method results limited to data appropriate for the caller.
- Prefer data parsers for structured input. Reserve `safe_eval` for explicitly
  trusted administrative expressions. Reject unsafe deserialization.
- Restrict resource paths and modes. `odoo.tools.file_open` confines paths
  but can open an existing file for writing.
- Use the framework's secret comparison helpers such as `odoo.tools.consteq`
  for in-memory token comparisons. Keep secrets out of logs and responses.
