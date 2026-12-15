# Tests

- Use `TransactionCase` (or `HttpCase` for web). The Odoo 19
  `odoo.addons.base.tests.common.BaseCommon` disables mail side effects, but
  its default `setup_independent_user()` and `setup_independent_company()`
  return `None`: it keeps the superuser environment and the main company.
  For access-control tests create explicit non-admin users (for example with
  `new_test_user`) and execute the checked operations with `with_user(user)`.
  Create and assign independent companies when the scenario needs them;
  inheriting `BaseCommon` alone does not provide that isolation.
  Use `TransactionCaseWithUserDemo`/`HttpCaseWithUserDemo` when demo data is
  needed (it is not guaranteed present). Assert behavior, not implementation.
- **Odoo 19 defaults** are `standard` and `at_install`, not `post_install`.
  For a fully installed registry use `@tagged('post_install', '-at_install')`;
  `HttpCase`/tours normally belong to `post_install`. Ensure exactly one
  of `at_install` and `post_install`; both may run twice, neither may skip
  execution. Odoo only logs a warning. Tests run for installed modules.
  Verify collection counts, skips, failures and errors.
- Silent skips: a test file must be named `test_*.py` **and** imported from
  `tests/__init__.py`; the test class must be *defined* in that file (a class
  merely imported into it is skipped); and inherited `test_*` methods are not
  collected: a subclass defining no tests of its own runs nothing unless it
  sets `allow_inherited_tests_method = True`.
- `assertQueryCount` only when strictly necessary, and never inside a business
  test: it breaks on any unrelated ORM change. Keep it to dedicated
  performance tests, paired with `@warmup` (and `@users`); only *exceeding*
  the budget fails; a lower count merely logs, so keep budgets exact.
- Wrap expected-error and warning logs in `mute_logger(...)` so the expected
  ERROR or WARNING never reaches the runbot log.
- Tours: a step that triggers a page unload must set `expectUnloadPage: true`,
  and the last step must leave the client in a stable state (no pending edits
  or in-flight requests) to avoid teardown race conditions.
