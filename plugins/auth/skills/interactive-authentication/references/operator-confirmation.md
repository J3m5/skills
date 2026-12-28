# Confirm a diagnostic on Android, then authenticate on the desktop

Use this route only when an operator requested the real action, the project
provides the matching tasks, and the trusted phone and workstation are
available. Check the target and launcher first. Follow the
[Linux elevation check](local-authentication.md#check-linux-elevation-before-prompting).
Never use a phone, SSH or another process to bypass a denied operation.

1. Inspect the project's supported diagnostic arguments and the host policy.
   Run `mise run auth:operator check` in an authorized context. It sends
   no notification. A missing enrollment requires a separate operator
   decision. Only use `pair` for explicitly requested enrollment. Never
   share the enrollment payload or copy a simulation token.
2. Start one interactive request with the exact argument vector. For an
   explicitly approved root identity check, use
   `mise run auth:operator request -- /usr/bin/id -u`.
   Communicate the comparison code, account, target and command first.
   Enter `send` once when the operator is ready. Never provide a phone
   decision through the terminal.
3. The operator checks the entire label in the authenticator, then verifies
   the same code and command in the private SSH window before entering
   their sudo password. No password crosses the agent conversation.
   Android confirms the request to open the window. The remote sudo
   policy independently decides whether the command may run.
4. Verify the terminal result and task status. A phone confirmation alone
   is insufficient. On refusal or cancellation, stop. A disconnected
   controller may leave a window open. Ask the operator to close it and
   establish the outcome before considering another request.

This workflow adds no sudo privileges. A phone verifier writable by the
requesting account cannot enforce an independent second factor for that
account. Keep any host-wide policy change outside this workflow.
