# Point of Sale synchronization in Odoo 19

## Locate the missing acknowledgement

Track the order UUID, payment-line UUIDs, POS configuration, session and
terminal transaction reference separately. Distinguish what the cashier
saw, what survived in the browser, what the terminal confirmed and what
the server committed. A printed receipt alone cannot establish all four.

- **Client.** On connection loss during validation, the
  [payment validation handler](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/point_of_sale/static/src/app/utils/order_payment_validation.js#L240-L255)
  requests immediate IndexedDB persistence. A server RPC error follows
  a different path. Check which fields survive serialization and reload.
  Preserve unsynced local data during diagnosis.
- **Transport.** The [POS store](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/point_of_sale/static/src/app/services/pos_store.js#L1602-L1655)
  serializes pending orders and calls `pos.order.sync_from_ui`. Follow
  acknowledgements per order. A lost response can follow a successful commit.
- **Server.** The [order handler](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/point_of_sale/models/pos_order.py#L1276-L1342)
  looks up the UUID. It can create a missing order or update a draft.
  An existing non-draft order is returned without the normal order rewrite.
  Compare its actual lines and payments with the intended sale. Retain the
  original identifiers when recovering the same operation.
- **Session.** When processing a new order or draft for a closing or closed
  session, the [native session check](https://github.com/odoo/odoo/blob/b403e3dabb7b4abbf12aa4e6918410a9f0a8aebf/addons/point_of_sale/models/pos_order.py#L34-L76)
  looks for an open session on the same configuration. If none exists,
  surface the unresolved order and preserve it for recovery.

## Terminal and replay

If the terminal result is unknown, reconcile that operation with the
provider first. Replaying a POS sync must not initiate another debit.
Check the connector's offline capabilities independently of POS order
storage. A terminal payment may use `pos.payment` without a web
[`payment.transaction`](payments.md).

Test with a simulated terminal and an isolated POS. Interrupt before
server receipt and again after commit but before the reply. Reload and
reconnect. Verify one order, the expected payment lines, correct stock
effects and no repeated terminal operation. Include split tender,
a closed session and a return linked to the original line where supported.
Use [Hoot](../skills/odoo-web-guidelines/guidelines/tests.md) for client
transitions and a server test for persisted state.
