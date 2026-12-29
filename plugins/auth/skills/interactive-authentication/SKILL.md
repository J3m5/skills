---
name: interactive-authentication
description: >-
  Choose the trusted approval channel for sudo, system installs, protected
  files and remote administration. Prefer Android approval for sudo on
  configured Linux hosts. Check NoNewPrivs and Codex review before prompting.
  Coordinate SSH, desktop Polkit, askpass and Bitwarden. Verify the result.
---

# Interactive authentication

Confirm the operation and target are in scope. Identify where the agent
runs, which identity performs the action and where the operator can respond.
Use existing authorized access when sufficient. Otherwise initiate the
appropriate trusted prompt for the requested step.

For Linux sudo, check the target account's
[Android sudo configuration](references/android-sudo.md) first. Where
configured, prefer it over a desktop or password prompt unless the operator
explicitly chose another channel. A lab enrollment or a phone notification
alone does not establish this route.

For explicit password use on a headless server, prefer the operator's
[private SSH terminal](references/desktop-actions.md#remote-sudo).
Verify how the prompt reaches the operator. A configured `SUDO_ASKPASS`
can read only a TTY. An agent terminal cannot take private input.

| Where approval is needed             | Channel                                                                     |
| ------------------------------------ | --------------------------------------------------------------------------- |
| Local administration or application  | [Local sudo, Polkit or application UI](references/local-authentication.md)  |
| Remote host                          | [SSH login and remote sudo](references/remote-authentication.md)            |
| Vault on the operator's desktop      | [Bitwarden Desktop and CLI](references/bitwarden.md)                        |
| Phone then operator SSH terminal     | [Android confirmation and native sudo](references/operator-confirmation.md) |
| Disposable guest with phone approval | [Mobile approval exercises](references/mobile-approval.md)                  |

Before requesting Linux sudo, check [NoNewPrivs on the target](references/local-authentication.md#check-linux-elevation-before-prompting).
A blocked privilege transition occurs before password entry. Respect host
denials and never route around a restriction through another process.

For other operations, prefer a [native desktop action](references/desktop-actions.md) when it
covers the request. For a server, check existing project tasks that open
a direct SSH session on the operator's desktop. Use the
[desktop relay](references/desktop-relay.md) only for an eligible operation
with a trusted return route. Choose one channel before requesting input.

One task can cross several rows. Request only the missing approval at each step.
For sandbox permissions use the host's approval flow. A refusal there
cannot be resolved by switching authentication channels.

Before prompting, name the action, target and where to respond. Keep
credentials outside chat and tool output. When agents share work, assign
one agent to follow a pending request so it only appears once.

After approval, follow the original operation to completion, resume the
task and verify the result on the target. Respect cancellation. If the
outcome is uncertain, check state before retrying. If no private channel
is available, finish independent work and hand off only the blocked step.
