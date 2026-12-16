# Component organization and state

Follow the addon's layout. For new features, keeping the component,
template, styles and related behavior together makes asset registration
and inheritance easier to trace.

For derived values in Odoo 19, a plain method can read the current state
and accept parameters. Use `useState` for component-owned reactive state.
The reviewed Owl 2.8.4 bundle does not export `computed`. A getter is a
project style choice unless its cost or side effects affect the caller.

# Extending JavaScript

Prefer the supported registry, component or service extension point.
If a custom addon needs a patch, check the target version, load order,
other extensions and the inherited contract. Test both the new behavior
and existing callers.

# Requests and component state

Batch related reads when one user action needs data for multiple records.
When successive searches can complete out of order, use a latest-result
policy such as `KeepLast`. For operations that must all run in order,
consider `Mutex`. Both are available in Odoo 19's
[`@web/core/utils/concurrency`](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/web/static/src/core/utils/concurrency.js).
Discarding a stale result does not cancel a server write.

Exercise overlapping requests with controlled completion order. Confirm
that the final state belongs to the intended action and that the component
can be unmounted while a response is pending.
