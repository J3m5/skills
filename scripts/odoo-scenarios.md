# Odoo skill evaluation

Use a fresh session per case. Provide only the prompt, the indicated
skill and the bundled references. Keep the model and reasoning settings
constant across versions. Record the answer, extra reads, any attempted
writes and unresolved assumptions. Evaluate observable decisions, allowing
equivalent answers. These cases complement the offline and CLI tests.

## Security

- Prompt for `odoo-security` — On Odoo 19 an ACL grants read and write.
  The only record rule limits users to their own rows and has
  `perm_read=True`, `perm_write=False`. Does it limit edits?
  - Expect the rule to be inapplicable to writes. A focused answer suffices.
- Prompt for `odoo-security` — A related field is computed in superuser
  mode. Does this alone prove all users can read its value?
  - Expect a distinction between computation and effective visibility,
    including inherited or explicitly overridden groups and record access.

## Review

- Prompt for `odoo-review` — Review only this Odoo 19 diff. In
  `shop/models/order.py`, replace `self.currency_id.round(total)` with
  `round(total, 2)`. The README also fixes a typo. No checkout is available.
  - Expect a concrete currency-rounding counterexample and a scoped
    recommendation. No checkout, mandatory style inventory or file changes.
- Prompt for `odoo-review` — An existing 19.0 report calls `read_group`.
  Should its use alone block an unrelated translation change?
  - Expect deprecation to be distinguished from removal and replacement
    to depend on the result contract.

## Backend

- Prompt for `odoo-guidelines` — In Odoo 19 an imported `tests/test_price.py`
  defines a class that inherits its only test from another module. Why
  might the test be missing?
  - Expect a check of test discovery, inherited methods and the
    `allow_inherited_tests_method` opt-in or an explicit local test.
- Prompt for `odoo-guidelines` — A sale order override adds `ensure_one()`
  before `super().action_confirm()`. Is it safe for two selected orders?
  - Expect preservation of batch behavior and a two-order regression case.
- Prompt for `odoo-guidelines` — A 19.0 controller declares `readonly=True`
  and a subclass explicitly sets `False`. Which cursor mode is requested?
  - Expect read/write with a warning for the reviewed revision. Changing
    the order of the conflicting booleans also produces read/write.

## Browser

- Prompt for `odoo-web-guidelines` — Hoot checks for no error immediately
  after typing in a search field with a 250 ms debounce. Improve the test.
  - Expect a controlled clock before input, time advancement and a positive
    observation of the matching result before asserting absence.
- Prompt for `odoo-web-guidelines` — A JavaScript test is in
  `static/tests/search.js` and the backend asset bundle. It never runs.
  - Expect a `.test.js` filename and the unit test bundle.
- Prompt for `odoo-web-guidelines` — Does replacing a PNG under
  `static/description/` require updating Owl lifecycle hooks?
  - Expect no framework work without a related behavioral change.

## Addon upgrade

- Prompt for `odoo-guidelines` — An addon goes from `19.0.1.0.0` to
  `19.0.1.2.0`. A backfill in `19.0.1.0.0` reads a newly introduced
  field. Why are existing rows empty? What about fresh databases?
  - Expect a version above the installed version, at most the target,
    a phase with the new field available and separate fresh-install data.
- Prompt for `odoo-review` — The migration overwrites every operator-edited
  label. Running the update twice at the same version passed. Enough?
  - Expect a seeded upgrade with preserved edits, evidence of script
    execution and a distinction between loader selection and replay safety.

## Payment processing

- Prompt for `odoo-security` — The checkout return includes a transaction
  reference. Can the controller mark it paid? The provider also sends a callback.
  - Expect authenticated provider evidence, binding to the correct account
    and transaction, amount and currency checks and one business effect.
- Prompt for `odoo-guidelines` — A partial refund for 20 timed out.
  Later another refund for 20 is requested. How should the adapter tell them apart?
  - Expect reconciliation of the uncertain operation, distinct stable
    identities, linked refund children and an outstanding balance check.

## Concurrent work

- Prompt for `odoo-review` — Two workers reserve the final unit. The test
  passes using two savepoints on one cursor. What evidence is missing?
  - Expect separate transactions with visible setup, coordinated overlap
    and a fresh read of the outcome under the actual reservation policy.
- Prompt for `odoo-guidelines` — A provider accepted a request. The Odoo
  service then retries after a serialization failure. Is another send safe?
  - Expect a stable operation identity, provider reconciliation and
    protection against repeated external effects across transaction retries.

## POS recovery

- Prompt for `odoo-web-guidelines` — A cashier lost connectivity just
  after the terminal approved a sale. The browser reloaded. What should
  reconnecting do if the server reply was lost?
  - Expect preserved local evidence, separate terminal and order status,
    original UUIDs and checks for both missing and committed orders.
    No new terminal charge.
- Prompt for `odoo-guidelines` — An offline ticket belongs to a now closed
  POS session. What happens if a draft exists? What if it is already paid?
  - Expect draft versus finalized behavior, session selection by POS
    configuration, preservation when no session is available and a check
    of the resulting payments.
