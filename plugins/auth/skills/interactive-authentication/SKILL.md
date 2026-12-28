---
name: interactive-authentication
description: >-
  Complete authorized tasks that need interactive authentication, including
  system installs and protected file changes. Coordinate local or remote sudo,
  SSH askpass relays from headless servers to the operator's Linux desktop,
  and Bitwarden prompts. Diagnose Linux NoNewPrivileges failures before
  prompting. Verify the result.
---

# Interactive authentication

Confirm the operation and target are in scope. Identify where the agent
runs, which identity performs the action and where the operator can respond.
Use existing authorized access when sufficient. Otherwise initiate the
appropriate trusted prompt for the requested step.

| Where approval is needed            | Channel                                                                    |
| ----------------------------------- | -------------------------------------------------------------------------- |
| Local administration or application | [Local sudo, Polkit or application UI](references/local-authentication.md) |
| Remote host                         | [SSH login and remote sudo](references/remote-authentication.md)           |
| Vault on the operator's desktop     | [Bitwarden Desktop and CLI](references/bitwarden.md)                       |

Before requesting Linux sudo, check [NoNewPrivs on the target](references/local-authentication.md#check-linux-elevation-before-prompting).
A blocked privilege transition occurs before password entry. Respect host
denials and never route around a restriction through another process.

If sudo can elevate on a headless server and the operator uses another PC,
check the [desktop relay](references/desktop-relay.md) before handing off
a command. A missing controlling terminal only rules out a TTY prompt.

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
