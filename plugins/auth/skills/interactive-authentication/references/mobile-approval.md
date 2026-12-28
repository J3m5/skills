# Mobile approval exercises

Use only for an explicitly requested test in a disposable guest. Real host
administration needs its own authorized channel. Check the caller and the
guest separately. Never change sandbox settings to obtain elevation.

## Choose a scenario

Inspect the project's tasks and guest policy first. Where these tasks exist,
run the matching offline case before contacting the operator.

- For independent requests, use `mise run auth:session 24.04`. Submit one
  JSON line on stdin. Each entry contains an argument array and an offline
  decision, for example
  `[{"argv":["/usr/bin/whoami"],"simulate":"accept"}]`.
  Keep arguments separate, including empty strings. Use only harmless,
  synthetic diagnostics within the guest policy. Arguments are displayed
  and can be logged. Never include secrets.
- For the phone exercise, use `mise run auth:session:mobile 24.04` with
  only the `argv` field per entry. One batch can contain several outstanding
  requests. Never supply a decision or replay a denied operation. A busy
  controller cannot accept a second batch.
- Only the fixed mixed regression (`auth:approval` and
  `auth:approval:mobile`) requires A accepted and B explicitly declined
  before releasing A. Two approvals block both in this scenario alone.

## Verify the outcome

1. Confirm operator readiness, guest identity, exact actions and who owns
   the exercise. Announce the non-secret comparison labels before delivery.
   Never request an OTP, enrollment URL or screenshot.
2. Match each label and action in the authenticator, regardless of arrival
   order. Opening a notification does not select a specific request.
   Leave ambiguous requests unapproved.
3. For independent requests, verify each actual exit status and output
   against its own decision. Two intended approvals can both succeed.
   A refusal or timeout must not cancel an unrelated approval. A nonzero
   batch status may mean partial execution. Never retry the entire batch.
4. Verify guest removal and relay closure. Report what was simulated and
   what ran. If the requesting account also controls the verifier, the
   exercise cannot establish independent authorization for the host.
