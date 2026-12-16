# Hoot and tours in Odoo 19

## Discovery

For [JavaScript unit tests](https://www.odoo.com/documentation/19.0/developer/reference/frontend/unit_testing.html),
check the addon's `static/tests/` path, the `.test.js` suffix and inclusion
in `web.assets_unit_tests`. Confirm the runner collected the intended case.
For a tour, check the tour registration, asset bundle and matching
[Python runner](../../odoo-guidelines/guidelines/tests.md).

## Timers and negative assertions

For a debounced action, call `freezeTime()` before the action schedules
the timer. Use `await advanceTime(delay)` to advance the mocked clock.
Wait separately for a result specific to this action, including RPC
completion and rendering. An absence assertion can pass before the action
runs or when the selector is wrong.

For example, with the search UI mounted, a known 250 ms debounce and a
fixture returning a distinct result for the query:

```js
import { advanceTime, animationFrame, freezeTime, waitFor } from "@odoo/hoot-dom";
import { expect } from "@odoo/hoot";
import { contains } from "@web/../tests/web_test_helpers";

freezeTime();
await contains(".o_search_input").edit("Atlas", { confirm: false });
await advanceTime(250);
await waitFor(".o_result[data-code='atlas']");
await animationFrame();
expect(".o_search_error").toHaveCount(0);
```

When testing removal, first observe the element while present. For an
element that should never appear, verify the selector against a failing
fixture and wait through the relevant render cycle. A frame cannot replace
a pending network response. In a tour, use a positive transition before
checking absence and leave the UI settled.
