# Native Linux desktop approvals

Check the project's existing tasks and the installed desktop tools. Prefer
a task that shows the exact authorized action without asking the operator
to select a task, paste commands or share terminal input. Announce the
target, account and effect. Verify the expected local session is active
and unlocked. Stop on ambiguous identity, denial or cancellation.

## Linux Mint packages

For a requested package from the configured repositories, prefer Mint's
[Aptkit](https://github.com/linuxmint/aptkit) or
[Captain](https://github.com/linuxmint/captain) when it covers the exact
operation. Respect the project's package manifest and deployment owner.

- Check installed state, candidate version, trusted origin and dependencies.
  Simulate first. With Aptkit, creating a transaction with `wait=False`
  and simulating it leaves installation pending. Review changes before
  submitting that same transaction. Stop on unexpected removals or sources.
- Show the package, version and target before submission. The application
  asks [Polkit](https://polkit.pages.freedesktop.org/polkit/polkit.8.html)
  about its own action. A cached grant may skip the password dialog.
  Let the system agent own authentication. Never collect a password.
- Check the transaction result and installed version independently. A GUI
  exit code or successful [pkcheck](https://polkit.pages.freedesktop.org/polkit/pkcheck.1.html)
  probe alone cannot establish installation or authorize a different action.

## Remote sudo

For configured sudo targets, prefer [Android sudo](android-sudo.md).
Otherwise, prefer the operator's existing trusted SSH client directly to the target.
This avoids sending a password through a separate controller. Use only a
reviewed, fixed action in an eligible context. Respect the
[Linux elevation check](local-authentication.md#check-linux-elevation-before-prompting).
Never use a desktop launcher to escape a blocked context.

- Verify the SSH alias and pinned host key before opening a window. Require
  noninteractive SSH login, disable forwarding and confirm the account,
  host, terminal and elevation context again in the actual remote command.
- Let the desktop terminal own the SSH TTY and the remote sudo prompt.
  Show the target and command before execution. If fresh authentication is
  required, check the installed sudo's support for `-k` with a command.
  Passwordless rules can still skip a prompt. Obtain explicit consent
  separately when required. Never broaden sudoers.
- Return only completion status to the agent. A terminal launcher can exit
  before SSH finishes. Follow the actual operation and verify the target.
  On timeout or disconnect, inspect state without replaying the action.
