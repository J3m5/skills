# Controllers

- Routes are methods decorated with `@route` on a `http.Controller` subclass.
  Always re-decorate an **override** with `@route` (an undecorated override
  still works: the framework auto-decorates it and logs a warning). An empty
  `@route()` keeps the parent's arguments and any argument overrides the
  parent's, except `type`, which an override can never change (ignored with
  a warning). For conflicting explicit boolean `readonly` values, the
  [19.0 merger](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/odoo/http.py#L954-L983)
  warns and sets read/write in either direction. Omitting the option
  inherits it. Check callables separately. Cursor selection does not
  grant business permissions.
- Set the right `auth` on each route (`user`, `bearer`, `public`, or `none`):
  a `public` route must not expose internal data or perform privileged writes
  (see the `odoo-security` skill). Odoo 19 validates a bearer API key through
  its native `_check_credentials(scope='rpc', ...)` path. It does not support
  a `bearer_scope` route option: declaring one does not restrict access.
  Check the authenticated user's model and business permissions explicitly.
- Route `type` is `'http'`, `'jsonrpc'`, or `'json2'`; `type='json'` is a
  deprecated 19.0 alias of `'jsonrpc'`.
