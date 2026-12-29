# Mobile approval exercises

Use only for an explicitly requested test in a disposable guest. Real host
administration needs its own authorized channel. Check the caller and the
guest separately. Never change sandbox settings to obtain elevation.

## Identify the checkout

Use `mise tasks` to distinguish the standalone verification project from
the deployment controller. In the standalone project, run `mise run check`
then use `lab:session` for simulated decisions or `lab:isolated` for an
unpaired refusal. These tasks cannot request live approval.

On the controller, review the pinned revision and use its documented
`auth:setup` and `auth:test` tasks when preparing the integration.
Keep the managed clone separate from development. Stop on local edits or
a version mismatch. Never switch to a floating branch to get past a
failed check. A source update does not upgrade a running verifier.

## Choose a scenario

Inspect the project's tasks and guest policy first. Where these tasks exist,
run the matching offline case before contacting the operator.

- When the project provides a persistent verifier, check the existing
  registration with its read-only task before a guest test. Confirm which
  machine owns the registration and which guest executes the command.
  Compare the exact arguments and code before sending. Verify the same
  registration after the verifier restarts. Keep the token between tests.
  Stop on missing state or a failed check. Installation and enrollment
  require separate operator intent. A decision relayed by the requester
  cannot establish independent authorization for the host.
- To test a verifier running under a separate guest account, prefer
  `mise run auth:isolated` with a single JSON line such as
  `[{"argv":["/usr/bin/whoami"]}]`. Confirm the unpaired denial.
  Run `mise run auth:isolated:mobile` interactively with the same input
  format and a fresh disposable enrollment. Enter `start` after pairing,
  announce the comparison labels, then enter `send` once. For a refusal
  test, send one request with recognizable output. Each accepted request
  can execute independently. Remove only the test enrollment afterward.
  The host and the container administrator remain trusted.
- For independent requests, use `mise run auth:session`. Submit one
  JSON line on stdin. Each entry contains an argument array and an offline
  decision, for example
  `[{"argv":["/usr/bin/whoami"],"simulate":"accept"}]`.
  Keep arguments separate, including empty strings. Use only harmless,
  synthetic diagnostics within the guest policy. Arguments are displayed
  and can be logged. Never include secrets.
- For the phone exercise, use `mise run auth:session:mobile` with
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
