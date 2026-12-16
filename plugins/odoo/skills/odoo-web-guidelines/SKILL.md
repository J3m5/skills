---
name: odoo-web-guidelines
description: Build and test Odoo web client JavaScript, Owl components and templates, SCSS, assets, POS clients, Hoot tests and tours.
---

# Odoo web development

Match the browser code to the Owl and Hoot bundles shipped by the target
Odoo checkout. For version-specific guidance, see [19](../../references/odoo-19.md)
or [20](../../references/odoo-20.md). A current standalone Owl example can
depend on hooks missing from an older bundle.

## Choose the relevant layer

- [JavaScript](guidelines/javascript.md) covers component state, extension
  points, batching and concurrent requests. Check whether a registry or
  supported extension point already covers the change.
- [Owl templates](guidelines/templates.md) covers client rendering,
  accessibility and component identity. For server views, use the
  [XML guide](../odoo-guidelines/guidelines/xml.md).
- [Styles](guidelines/scss.md) covers SCSS conventions. Follow the target
  addon's existing conventions for names and formatting.
- [Assets](guidelines/assets.md) and the [manifest](../odoo-guidelines/guidelines/manifest.md)
  cover resources and bundle registration. Check which bundle the target
  page actually loads.
- [Point of Sale](../../references/pos.md) for offline persistence,
  order synchronization and terminal recovery.
- [Hoot and tours](guidelines/tests.md) covers test discovery, timers and
  observable UI transitions. For Python tour runners and installation tags,
  see [backend tests](../odoo-guidelines/guidelines/tests.md).

Apply client conventions to authored code in `static/src/` and
`static/tests/`. Handle vendored libraries, images and module descriptions
according to their own purpose. A path under `static/` alone does not
establish an Owl component or a need for a framework review.

For maintenance of these guides, see [authoring guidance](../../references/authoring.md).
