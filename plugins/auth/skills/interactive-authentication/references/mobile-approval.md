# Mobile approval exercises

Use only for an explicitly requested test in a disposable guest. For real
administration use the target's normal approval flow. A test grants no
password, session or permission on the host.

1. Find the project's documented tasks with `mise tasks`. Confirm the
   intended guest, identities, exact arguments and expected decisions.
   Check which account controls the verifier. If the requesting account
   also controls it, describe the result as a simulation.
2. Run the offline case first. Where available, `mise run auth:approval`
   checks concurrent decisions, including two approvals for a mixed test.
   Check the guest's observed execution for each request.
3. Before sending a notification, confirm operator readiness and ensure
   one agent owns the test. Prefer one request at a time. Use a paired
   exercise only when requested, with the reviewed task and release
   (for example `mise run auth:approval:mobile 26.10`).
4. Announce the non-secret comparison labels before delivery. Ask the
   operator to match each label and action in the authenticator, regardless
   of arrival order. Never request an OTP, enrollment URL or screenshot.
   A notification opens the app. It does not identify the selected request.
5. For the mixed test require two distinct pending transactions, final
   acceptance of A and explicit rejection of B before releasing A.
   On ambiguity, cancellation, timeout or two approvals, expect neither
   command to run. Check actual outcomes and report any discrepancy.
   Stop without automatically retrying.
6. Verify guest removal and relay closure. Keep enrolled state private.
   Report what was simulated, what the operator saw and which command
   actually ran. A comparison label alone cannot bind a command to a device.
