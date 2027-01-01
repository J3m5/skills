# Marketplace release notes

## 2027-01-01

### GitHub 0.2.0

Describe when to use gh directly for repository creation, administration,
Actions and other operations with limited Codex connector support.
Wait for PR events and verify the current state after connecting.
Cover review attachments, issue artifacts and expiring credentials.

## 2026-12-29

### Auth 0.6.2

Check whether the configured sudo helper uses a terminal or a graphical prompt.

### Auth 0.6.1 and Herdr 0.1.1

Check Linux privilege restrictions in the reviewed execution context.
Distinguish agent jobs, private operator input and safe observation in Herdr.

### Auth 0.6.0

Prefer per-command Android approval for sudo on configured hosts. Preserve
argument boundaries and the normal host review. Stop on denial or ambiguity.

### Auth 0.5.3

Distinguish offline approval labs from the deployment controller. Check
the pinned verifier before requesting live confirmation.

### Docs 0.3.1

Resolve the example bare repository relative to the reference workspace so
the same configuration works in any checkout location.

### Tooling 0.5.2

Use the installed mise guide for syntax. Look for custom steps that native
mise features can replace, check project trust and lazy installs, and verify
the original workflow before removing an old entry point.

### Herdr 0.1.0

Add separate guides for persistent terminals and Desktop layouts. Monitor
both upstream tag streams and the manuals shipped with their binaries.

## 2026-12-28

### Auth 0.5.2

Distinguish reusable phone registrations from temporary guest enrollments.
Check persistence across restarts and keep guest decisions scoped to the guest.

### Auth 0.5.1

Guide isolated approval tests with a separate verifier account, a temporary
phone enrollment and individual command results. Test refusals separately.

### Auth 0.5.0

Confirm a supported diagnostic on Android before opening the operator's
private SSH terminal. Match the command and comparison code on both
devices and verify the separate sudo result. Keep guest tests separate
from host authentication.

### Auth 0.1.2

Check Linux NoNewPrivs before prompting for local or remote sudo. Distinguish
a blocked elevation from a missing graphical prompt. Let the operator start
the approved action when their own session is required, then verify the result.

### Tooling 0.5.1

Use the mise guide to find the relevant workflow for machine setup, project
starters, hooks and local CI. Check the existing owner and verify replay
before replacing a working setup.

### Docs 0.3.0

Check local evidence for the target version before looking online. Use
primary sources for missing coverage, current information and requested
research.

### Docs 0.2.0

Find project-specific source and documentation pins in a shared local
workspace with mise. Check references offline, retain multiple revisions
and create independent trials. See the [workspace guide](plugins/docs/skills/doc-grounding/references/shared-workspace.md)
and [docsync guidance](plugins/docs/skills/doc-grounding/references/docsync.md).

## 2026-12-27

### Browser 0.2.2

Run the strict daemon check directly. Consider permission errors during
troubleshooting without a separate socket probe.

### Browser 0.2.1

Check Unix socket access in restricted sessions before diagnosing a
missing browser daemon. Keep the existing browser and permissions intact
when the sandbox prevents a connection.

### Browser 0.2.0

Invoke `$browser:browser-use` for existing Chromium sessions. Update saved
prompts to use the new name. The previous skill name has no alias.
Browser Use runs Python while Browser Harness checks and starts the daemon.

### Tooling 0.5.0

Find machine setup with `tooling:mise-bootstrap` and reusable project
starters with `tooling:mise-scaffolding`. Keep using `tooling:mise` for
native task, tool and environment decisions. Check ownership before
adopting an existing resource and compare upstream capabilities locally.

## 2026-12-23

### Tooling 0.4.3

Find native options before writing wrappers. Schedule Linux user tasks
with mise, check a Git revision while keeping local edits, and expose
task flags with Usage. Reuse hk builtins, handle multiple outgoing refs
and verify that required Arbitre jobs ran. Check pinned actions for
updates separately from workflow linting.

## 2026-12-19

### Tooling 0.4.2

Discover project tools with mise, verify typed checks on a fresh workspace,
and distinguish working files from staged content. Review hk command effects
and test Codex Stop decisions with both failing and repaired files.

## 2026-12-18

### Auth 0.1.1

Use a trusted Linux desktop to approve sudo on a headless server over an
existing SSH connection. Check the route without prompting and keep the
response out of agent output.

### Tooling 0.4.1

Route focused diagnoses directly to specialists. Check implicit installations,
workspace catalogs, staged workflow diagnostics and service shutdown order.

### Tooling 0.4.0

Use [tooling:dev-environment](plugins/tooling/skills/dev-environment/SKILL.md)
to audit or implement a development workflow spanning setup, hooks, local CI
and services. Check mixed file batches in hk and compare Arbitre findings
before and after changing event conditions.

### Tooling 0.3.0

Use [tooling:arbitre](plugins/tooling/skills/arbitre/SKILL.md) to review
workflows, preview repairs and rehearse GitHub Actions locally. The guide
covers migration from jactionlint, sandbox probes, skipped jobs, hk SARIF
diagnostics and reuse of validated revisions with mise.

### Tooling 0.2.0

Keep the existing `tooling:mise` and `tooling:hk` names alongside official
skills. Check [Pitchfork restarts](plugins/tooling/skills/mise/references/pitchfork.md)
and [Usage arguments](plugins/tooling/skills/mise/references/usage.md) across
mise tasks. Diagnose skill discovery in linked worktrees and prevent Git
environment leaks in hk steps that target another repository.

## 2026-12-16

### Odoo 0.2.0

Review a supplied diff without a checkout, ask a focused security question
or request a full audit. The Odoo 19 guides cover batch actions, inherited
routes, related fields, HTML rendering, Owl and Hoot tests.

New [references](plugins/odoo/README.md#odoo-19-references) cover addon
upgrades, payment transactions, concurrency and offline POS recovery.
The four skill names and project activation settings are unchanged.
Maintainers can compare the reviewed upstream snapshot with Odoo 20 using
`mise run --raw odoo:compare`.

### Browser 0.1.1 and Testing 0.1.1

Use [Playwright CLI](plugins/browser/skills/playwright-cli/SKILL.md) in Browser
to reproduce interactions, capture traces and debug tests from the terminal.
The [Playwright Test guide](plugins/testing/skills/test-engineering/references/playwright.md)
in Testing covers shared accounts, role isolation, retries and failures
under parallel load. Either plugin can be installed independently.

### Git 0.1.1

The [conflict guide](plugins/git/skills/git-core/references/commits-and-index.md#conflicts)
shows how to inspect the index before staging, identify each side during a
merge or rebase and resolve modify/delete conflicts. It also covers generated
files and lockfiles.

### Claude Code support

[Install in Claude Code](README.md#install-in-claude-code) to use the same
12 plugins and 19 skills as Codex. Both catalogs point to the same files.

- **Docs 0.1.1** recommends `AGENTS.md` for shared instructions and explains
  when Claude Code gives its own files precedence.
- **Tooling 0.1.1** documents the `claude-code` target for hk.
- **Web 0.1.1** keeps Modern Web Guidance manual in both clients.
  Use `$web:modern-web-guidance` in Codex or `/web:modern-web-guidance` in Claude Code.

The remaining five plugins stay at `0.1.0`.

## 2026-12-15 — Initial marketplace split

The marketplace introduced 12 independent plugins, each starting at
`0.1.0`. The 19 skills are listed in the [plugin inventory](README.md#plugins).

**Breaking change.** The previous `engineering-skills` and `odoo-skills`
identifiers retire. Existing installations require an explicit migration.
The former GitHub skill becomes `github:gh` and GitLab CI becomes
`gitlab:gitlab-ci`. See the [migration guide](README.md#migration) before
refreshing a marketplace or moving a checkout with linked skills.

The batch installer previews by default. New checks validate namespaces,
project isolation and rollback in temporary profiles.

The older entries below describe the former Engineering Skills plugin.

## 0.8.1

The [Valibot skill](plugins/valibot/skills/valibot/SKILL.md) distinguishes narrowing the
original input with `v.is` from obtaining parsed output or issues with
`v.safeParse`. It also explains when a simple guard can exclude arrays
without reading every value.

## 0.8.0

The new [Valibot skill](plugins/valibot/skills/valibot/SKILL.md) helps choose between a
local type guard and a schema in packages that already use Valibot.
It covers parsing external data and preserving unknown fields when editing
and saving a document.

## 0.7.1

The [GitLab CLI skill](plugins/gitlab/README.md) returns as a short guide
with automatic discovery. For project-only use, disable the plugin entry
and link the skill in each selected workspace. Check for local edits before
replacing a project copy installed for 0.7.0.
Pipeline work continues to use `gitlab-ci-skill`.

## 0.7.0

### Upgrading from 0.6.7

Review saved prompts, project instructions, skill links and any explicit
enable or disable rules. Update the following names wherever you use them.

| Previous skill              | Replacement                                                                             | Action                                                                                                                          |
| --------------------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `version-first-grounding`   | [`doc-grounding`](plugins/docs/skills/doc-grounding/SKILL.md)                           | Use the same skill for version checks, source verification and documentation mirrors. Reconcile any rules for both old entries. |
| `sandbox-escalation-policy` | [`interactive-authentication`](plugins/auth/skills/interactive-authentication/SKILL.md) | Use the new name for local and remote approval workflows. Sandbox permissions remain under the host's control.                  |
| `glab`                      | [Official GitLab CLI skill](plugins/gitlab/README.md)                                   | Install it in each project that needs it with `glab skills install glab`. Keep one active copy per project.                     |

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
  repeatable tests. [Browse](standalone/browse/SKILL.md) is available
  separately for environments with a configured MCP connection.
- [Modern Web Guidance](plugins/web/README.md) uses the installed
  CLI when available, disables telemetry on each call and reports partial
  scan coverage.

### For contributors

The repository includes [local privacy checks](README.md#privacy-before-publication)
and Markdown validation. Run `mise run --raw check` before publishing.
Use `mise run --raw plugin-test` to verify Codex discovery and invocation
against a local model stub, and `mise run --raw web-test` for the installed
Modern Web Guidance CLI.
