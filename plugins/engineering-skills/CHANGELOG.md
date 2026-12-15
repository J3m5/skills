# Engineering Skills release notes

## 0.8.1

The [Valibot skill](skills/valibot/SKILL.md) distinguishes narrowing the
original input with `v.is` from obtaining parsed output or issues with
`v.safeParse`. It also explains when a simple guard can exclude arrays
without reading every value.

## 0.8.0

The new [Valibot skill](skills/valibot/SKILL.md) helps choose between a
local type guard and a schema in packages that already use Valibot.
It covers parsing external data and preserving unknown fields when editing
and saving a document.

## 0.7.1

The [GitLab CLI skill](README.md#gitlab-cli-and-ci) returns as a short guide
with automatic discovery. For project-only use, disable the plugin entry
and link the skill in each selected workspace. Check for local edits before
replacing a project copy installed for 0.7.0.
Pipeline work continues to use `gitlab-ci-skill`.

## 0.7.0

### Upgrading from 0.6.7

Review saved prompts, project instructions, skill links and any explicit
enable or disable rules. Update the following names wherever you use them.

| Previous skill              | Replacement                                                                | Action                                                                                                                          |
| --------------------------- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `version-first-grounding`   | [`doc-grounding`](skills/doc-grounding/SKILL.md)                           | Use the same skill for version checks, source verification and documentation mirrors. Reconcile any rules for both old entries. |
| `sandbox-escalation-policy` | [`interactive-authentication`](skills/interactive-authentication/SKILL.md) | Use the new name for local and remote approval workflows. Sandbox permissions remain under the host's control.                  |
| `glab`                      | [Official GitLab CLI skill](README.md#gitlab-cli-and-ci)                   | Install it in each project that needs it with `glab skills install glab`. Keep one active copy per project.                     |

The plugin still includes `gitlab-ci-skill`. For project-only activation,
keep the plugin entry disabled and use a project copy. The official
`glab` skill and the CI skill cover different tasks.

In plain text, qualify plugin names, for example
`$engineering-skills:doc-grounding`. Use the unqualified name for a
standalone project skill. After upgrading, open a new Codex session and
check that each expected skill appears once. Modern Web Guidance requires
explicit selection and stays out of automatic discovery.

### Changes

- Git and GitHub guidance covers partial commits, change rationale,
  attachments, review comments and release verification.
- Documentation, testing and writing guidance focuses on project conventions,
  realistic failure cases and preserving approved wording.
- The mise and hk skills cover tool selection, project overrides and hook
  behavior alongside the official hk skills.
- Browser Harness supports existing Chromium sessions. Playwright covers
  repeatable tests. [Browse](../../standalone/browse/SKILL.md) is available
  separately for environments with a configured MCP connection.
- [Modern Web Guidance](README.md#modern-web-guidance) uses the installed
  CLI when available, disables telemetry on each call and reports partial
  scan coverage.

### For contributors

The repository includes [local privacy checks](../../README.md#privacy-before-publication)
and Markdown validation. Run `mise run --raw check` before publishing.
Use `mise run --raw plugin-test` to verify Codex discovery and invocation
against a local model stub, and `mise run --raw web-test` for the installed
Modern Web Guidance CLI.
