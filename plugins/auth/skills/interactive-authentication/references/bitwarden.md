# Bitwarden on the operator's desktop

## Coordinate an authorized vault interaction

Identify the intended account, server and CLI profile without exposing
identifiers in the report. An unlocked browser extension, Desktop and CLI
can have different states. Use an existing authorized session when it
covers the task. Preserve sessions that predate the operation. Locking a
shared CLI profile can disrupt other terminals. If a separate CLI profile
is already configured, keep the same `BITWARDENCLI_APPDATA_DIR` throughout
the operation, including cleanup.

For an operation that needs approval, use the application's native
desktop interaction when available. Start it through a trusted integration
that keeps the response and session material outside the agent's output.
If the only available interface would expose a master password, session key
or vault record, hand off just that private step to the operator.
An unexpected password fallback after cancellation is a reason to stop.

Resume the scoped operation after confirmation. Check a non-sensitive
outcome such as the expected item's presence. Close only temporary access
created specifically for the operation without disturbing existing access.
For a remote task keep desktop authentication local and verify the target
separately. Unlocking a vault does not authorize an export or server change.

## Linux desktop prompts

For a missing prompt, check that Desktop is running for the same account,
system authentication is enabled and a Polkit agent serves the graphical
session. With Flatpak, check the installed Bitwarden policy and the
package's desktop proxy against the matching release. The proxy location
can differ from a native package. Treat setup changes as a separate task.

The [2026.11.0 CLI guide](https://github.com/bitwarden/clients/blob/cli-v2026.11.0/apps/cli/README.md#unlock-with-desktop-biometrics)
describes the historical `biometrics-sdk-ipc` flag. The
[2026.11.2 CLI guide](https://github.com/bitwarden/clients/blob/cli-v2026.11.2/apps/cli/README.md#unlock-with-desktop-biometrics)
no longer requires it. Check the guidance for the installed CLI
and Desktop versions before attributing a missing prompt to that flag.
Leave server settings unchanged during diagnosis.

See [Linux desktop support](https://bitwarden.com/help/biometrics/) and
[the IPC migration](https://github.com/bitwarden/clients/pull/24587).
