# Remote authentication

## Locate the decision

For a task launched on a laptop against a server, identify the SSH client,
the destination account and any target identity required on the server.
Preserve host verification. Reuse an authorized connection if it covers
the target. A successful login establishes the remote account's access only.

- **SSH login** belongs to the client. A configured SSH prompt can appear on
  the operator's desktop. Batch mode disables interactive login prompts.
- **Remote sudo** belongs to the server. Check [Linux elevation](local-authentication.md#check-linux-elevation-before-prompting)
  in the target context before arranging any prompt. Check the destination's sudo
  implementation and the channel available in that session. Prefer
  [Android sudo](android-sudo.md) on configured targets. Otherwise use
  [direct SSH from the operator's desktop](desktop-actions.md#remote-sudo)
  when available. If only a trusted return route fits the operation, consider the
  [sudo askpass relay](desktop-relay.md). SSH login and sudo each have
  their own prompt mechanism.
- **Desktop application approval** may still belong on the laptop. For
  [Bitwarden](bitwarden.md), keep vault interaction on the operator's
  desktop. Verify the remote operation independently.

## Choose a reachable channel

For a headless target, an operator-controlled SSH session can provide
a remote terminal. SSH terminal allocation and a local agent PTY are
separate. If only the agent can interact with the terminal, identify
the smallest step requiring the operator's own session. An earlier sudo
validation elsewhere can be scoped to another terminal or parent process.

Keep passwords off the command input stream. A local dialog and a remote
command in a pipeline can start independently. Cancelling one may leave
the other running. Never forward a password through the agent.

## Resume without repeating a change

After the operator approves, follow the pending command to completion.
For example, when SSH already works and the operator can see a pending
sudo prompt in the remote terminal, direct them to that prompt. Once the
installation finishes, verify the version on the server.

If the connection drops, reconnect within the authorized scope and check
the actual remote result. If the result cannot be established,
report the uncertainty and avoid duplicating a non-repeatable operation.

See [OpenSSH](https://man.openbsd.org/ssh),
[BatchMode](https://man.openbsd.org/ssh_config#BatchMode) and
[sudo timestamp scope](https://manpages.ubuntu.com/manpages/noble/en/man5/sudoers.5.html).
