# Local administration and desktop applications

## Check Linux elevation before prompting

When the action would require a change of identity, inspect the context that
will actually launch sudo, after any required host approval. For remote
sudo, check on the remote host. On Linux, run this read-only check in that
execution context.

```sh
awk '$1 == "NoNewPrivs:" { print $2 }' /proc/self/status
```

A 1 inside the sandbox describes that process. If host execution is allowed,
use the normal review flow for the exact operation. Check again in the
reviewed context before invoking sudo. A reviewed diagnostic only covers
that diagnostic. A refused review ends the attempt.

- **1 after review** means a child inherits the restriction. Executing a setuid program
  cannot grant new privileges. This also applies to direct pkexec. Stop
  attempts to elevate from that context. Changing sudo variants, granting
  command approval or selecting an askpass helper cannot clear the flag.
  Never start a detached job, relay or privileged service to escape it.
- **0** allows the normal authorization check below. It does not establish
  permission to run the operation or guarantee a visible prompt.
- **Unknown** includes a missing field or unreadable procfs. Use available
  platform evidence. A sudo diagnostic about the no new privileges flag
  takes precedence over a check performed in another context.

To diagnose a persistent 1, compare Name, PPid, NoNewPrivs and Seccomp in
the launcher and its parents under /proc. Avoid command lines and environment
dumps. An app server can inherit the flag from a desktop process even with
Seccomp at 0. A sibling daemon or login shell says little about this path.

## Terminals and Herdr

An authorized job can run in Herdr when the target, command and normal
review are preserved and elevation is permitted there. Prefer the direct
reviewed invocation for one-shot sudo. Never switch to a terminal, SSH or
a daemon to evade a restriction. Android and askpass cannot clear it.

If the host denied the action or the operator cancelled, stop. Otherwise,
when the operator must perform a separately authorized step, identify
the target, exact action and expected effect. Offer one reviewed command
for the operator to start in their own trusted terminal where elevation is
permitted. This can be their private Herdr terminal if they control it
and it is safe for secrets. Never prefill, attach to or read that private
terminal, even after authentication. Verify the effect independently.

## Password prompts

Inspect the configured helper without executing it. A helper reading
`/dev/tty` requires an operator-controlled terminal. A variable pointing
to it does not establish a graphical prompt.

For graphical authentication, let `sudo -A` invoke the trusted helper.
Check that the operator's session can display it. If that session lacks
the agent's `SUDO_ASKPASS` setting, include the verified absolute helper
path in the command's environment for that invocation only. Never start the
helper directly or handle its output. Cached authorization can make a
prompt unnecessary. A successful operation alone cannot prove a dialog
appeared.

Check the result on the target before continuing. For example, verify the
intended owner, group, mode and unchanged file content. If only some steps
ran, report the remaining work. Avoid repeating a completed mutation.

See the [Linux kernel documentation](https://docs.kernel.org/userspace-api/no_new_privs.html)
and [process status fields](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html).

## Match the prompt to the operation

For configured sudo targets, prefer [Android sudo](android-sudo.md).
Otherwise, check [native desktop actions](desktop-actions.md) first. On an eligible
headless target, check both the operator's existing SSH client and the
[return route](desktop-relay.md) before concluding that no private channel
exists. Never switch channels after cancellation or denial.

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
