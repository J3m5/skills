# Owl templates

Identify the component and the bundle loading its template. Verify the
template name, props and extension target together. For a list that can be
filtered or reordered, choose a stable `t-key` representing the item so
focus and component state follow the correct row.

Prefer `t-out` with plain text for dynamic labels. For marked HTML, check
the [content's origin](../../odoo-security/references/data.md#html).
An icon-only button needs an accessible name on the control. Hide purely
decorative icons from assistive technology. Check keyboard behavior and
focus after asynchronous updates.

For a server-rendered page with an embedded component, check both the
[server view](../../odoo-guidelines/guidelines/xml.md) and the client mount.
