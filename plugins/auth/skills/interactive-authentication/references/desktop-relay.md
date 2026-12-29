# Approve server sudo on the operator's Linux desktop

Prefer [direct desktop SSH](desktop-actions.md#remote-sudo) where available.
Use this route when the operator authorized the exact administrative action
and expects the prompt on a trusted PC. Both machines and accounts must be
trusted to handle the response. The agent runs the operation on the server.
Only when authentication is needed does sudo start a private helper. The
helper connects back to the desktop and passes the graphical prompt's stdout
directly to sudo. The command keeps its own stdin.

## Establish the route without a password

- Check [Linux elevation](local-authentication.md#check-linux-elevation-before-prompting)
  on the server first. A relay supplies a prompt only when sudo can elevate.
- Check the target, requesting account, command scope and installed sudo's
  support for `-A`. Try existing authorization first. A failed TTY helper
  can mean that `/dev/tty` exists without a controlling terminal.
- Use an existing SSH alias for the operator's confirmed PC. A desktop
  connection to the server does not establish a route in the other direction.
  Check local operator instructions and existing SSH aliases. If ambiguous,
  ask which desktop to use. Never scan for hosts or add forwarding.
- Verify noninteractive login with host key checking. Check the active,
  unlocked graphical session belongs to the intended account. Inspect only
  the session fields needed. Verify the user service manager has the right
  display and the configured helper is trusted and executable. Stop on
  missing trust, an unexpected identity or a locked or ambiguous session.
- Probe the exact path with a harmless marker. Require exactly one expected
  line and a successful exit. Shell banners or wrappers that add stdout
  can corrupt the reply. A failed remote command must also fail locally.

For example, replace the reserved host with the confirmed SSH alias. Check
the remote account and session separately using `loginctl`.

```sh
ssh -nT -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  operator.example.org 'exec systemd-run --user --quiet --wait --pipe /usr/bin/printf "%s\n" relay-ok'
```

## Let sudo own the prompt

Tell the operator the target host, account, action and expected desktop
before starting. Use the existing desktop askpass program, for example a
reviewed Zenity wrapper that accepts a prompt as its first argument. Verify
that cancellation returns failure without a reply. Never run the real
helper directly for a test, including through an agent terminal.

Create a one-operation executable in a private directory on the server
with `umask 077`, `mktemp -d` and mode 0700. Install cleanup before use.
The example below is the **file content** for sudo alone. Substitute trusted
fixed values for the desktop, absolute helper path and descriptive label.
Keep shell interpolation and untrusted arguments out of the remote command.

```sh
#!/bin/sh
exec /usr/bin/ssh -nT -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  operator.example.org 'exec systemd-run --user --quiet --wait --pipe /usr/local/bin/desktop-askpass "Server example.org - sudo for operator - upgrade Git"'
```

Set `SUDO_ASKPASS` to that absolute file path for the approved invocation
only. Use `sudo -A` or a caller whose plan shows that it invokes `sudo -A`.
For an approved Git package update, inspect
`mise bootstrap packages upgrade --dry-run apt:git` before running
`SUDO_ASKPASS="$relay" mise bootstrap packages upgrade apt:git`.
Review any repository and package changes first. Keep the host's sandbox
approval independent of sudo.

Keep stdout private to sudo. Never capture the answer in a variable, log,
file, argument, clipboard or tool result. Avoid shell tracing, PTYs, output
mirroring, stderr redirection into stdout, and credential caching helpers.
A pipeline into `sudo -S` can send the answer to the child command when
authentication is cached. Never use that pattern.

## Finish or stop

Wait for the original process. On cancellation, stop without another prompt
or fallback. On disconnect or partial failure, inspect target state before
considering any retry. Remove the temporary helper and directory on success,
failure and interruption. Keep pre-existing desktop and SSH settings intact.
Verify the actual system result, such as `/usr/bin/git --version` and
`apt-cache policy git`. A tool manager shim can mask the system version.

See [sudo askpass](https://manpages.ubuntu.com/manpages/noble/man8/sudo.8.html),
[OpenSSH](https://man.openbsd.org/ssh) and
[systemd-run stream handling](https://manpages.ubuntu.com/manpages/noble/man1/systemd-run.1.html).
