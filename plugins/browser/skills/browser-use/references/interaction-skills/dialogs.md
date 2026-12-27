# Dialogs

Browser dialogs (`alert`, `confirm`, `prompt`, `beforeunload`) can pause page
JavaScript. Read the dialog's type and message from `page_info()["dialog"]`
or the `Page.javascriptDialogOpening` event from `drain_events()` before
choosing a response.

- For an informational `alert`, acknowledge it with
  `cdp("Page.handleJavaScriptDialog", accept=True)`.
- For a `confirm` or `prompt`, accept only when the user has authorized the
  specific action or input. Pause when the effect or intended input is unclear.
  For an authorized prompt response, pass its text as `promptText`.
- For `beforeunload`, stay on the page with
  `cdp("Page.handleJavaScriptDialog", accept=False)` to preserve unsaved work.
  Accept navigation only if the user explicitly authorizes leaving with the
  unsaved changes.

Handle each dialog individually through CDP. Check the resulting page state
before continuing. For Chromium's remote debugging prompt, see
[Connection troubleshooting](connection.md).
