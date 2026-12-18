# Local administration and desktop applications

## Match the prompt to the operation

When sudo runs locally on a headless host, check for an authorized
[SSH route to the operator's desktop](desktop-relay.md) before concluding
that no private channel exists.

A sandbox grant can permit access to a path while Linux still requires
another identity. An application login can succeed while the OS still
denies a write. Identify the process performing the protected action.
For a shell redirection the shell opens the file before the command runs.

| Context                                             | How to proceed                                                                                                                  |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Existing access covers the exact action             | Run it once and check the requested state.                                                                                      |
| Desktop application or Polkit action                | Start the supported action in the operator's graphical session. Let the application or system agent present its own prompt.     |
| Local sudo with a trusted configured askpass helper | Check that the installed sudo supports `-A` and the operator can see the helper. Let sudo invoke it for the authorized command. |
| Interactive terminal required                       | Use an operator-controlled terminal. A PTY owned solely by an agent cannot accept the operator's private input.                 |
| No suitable channel                                 | Complete independent preparation and identify the specific interaction still needed on that machine.                            |

For a desktop file operation already supported by GVfs, a Polkit prompt
may belong to the file manager's active session. Check the destination,
owner and mode after completion. A denied host action stays denied across
interfaces.

## Continue from the actual result

If access is uncertain, distinguish a missing prompt from a policy denial.
A successful identity check alone cannot establish that the requested
command is allowed. Classic sudo and sudo-rs can differ. Check the selected
binary's help when needed. A noninteractive invocation (`sudo -n`) can
execute the command if already authorized. Avoid using the real mutation as an access
probe and then repeating it.

For a separate graphical prompt, use only an established application
integration that handles the response privately. Masking a dialog does
not protect its stdout. Never collect the response through an agent tool.
If the operator cancels, end that attempt. If the application has already
started, observe its result before deciding what remains to do.

See [sudo](https://www.sudo.ws/docs/man/sudo.man/) and
[sudoers](https://www.sudo.ws/docs/man/sudoers.man/).
