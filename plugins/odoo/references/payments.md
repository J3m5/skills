# Payment transactions in Odoo 19

## Follow the transaction

Distinguish the checkout, the provider operation and the Odoo
`payment.transaction`. An order may have several attempts.
A browser return can trigger a status check. Establish the outcome from
authenticated provider evidence for the intended account and operation.
Treat a timeout as an unknown outcome. Reconcile the original request
before initiating another charge or refund.

In the [19.0 processing path](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/payment/models/payment_transaction.py#L738-L864),
`_process` uses the supplied transaction or looks one up by provider code
and extracted reference. Check how the integration binds the notification
to this transaction, provider account and company. Validate the notification
using the provider's contract before applying changes.

- Trace `_extract_reference`, `_validate_amount` and `_apply_updates` in the
  actual adapter. Amount checks can be skipped for validation operations
  or when `_extract_amount_data` returns `None`. Verify where amount,
  currency and minor units are established.
- Map provider states through the transaction's transition methods.
  Authorization can reserve funds without capture. Keep pending, authorized,
  completed, canceled and errored attempts distinct.
- Inspect [post-processing](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/payment/models/payment_transaction.py#L1081-L1122)
  separately. A status poll or cron can reach it. Check installed overrides
  for order confirmation, accounting and fulfillment. Verify settlement
  against the corresponding provider and accounting records when in scope.

## Refunds and repeated delivery

The [native refund path](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/payment/models/payment_transaction.py#L655-L736)
creates a negative child linked by `source_transaction_id`. Check provider
capabilities, the requested positive amount and currency, previous completed
refunds and any unresolved requests. A pending child needs reconciliation
before another attempt. Count each confirmed effect once. Distinguish a
partial refund from releasing an uncaptured authorization.

With a simulated provider, deliver the same confirmation twice, then an
older pending message. Verify one downstream effect and no state regression.
For a partial refund, test a lost acknowledgement and two distinct legitimate
refunds of the same amount. Compare the child links and resulting balance.
Use [concurrency checks](concurrency.md) for overlapping callbacks and
[POS recovery](pos.md) for terminal payments.

[Payment transactions](https://www.odoo.com/documentation/19.0/developer/reference/standard_modules/payment/payment_transaction.html)
· [Payment providers](https://www.odoo.com/documentation/19.0/developer/reference/standard_modules/payment/payment_provider.html)
