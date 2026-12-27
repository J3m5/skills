# Browser automation

For existing local Chromium tabs, use the Browser Use CLI with Browser Harness
when native access is unavailable. Use Playwright for repeatable test workflows.

## Playwright CLI

Install the executable using the [Playwright CLI guide](https://playwright.dev/agent-cli/introduction).
In Codex, use `browser:playwright-cli`.

Keep the entrypoint local. Sync the [Microsoft references](skills/playwright-cli/UPSTREAM.md)
and [license](skills/playwright-cli/LICENSE) from the recorded commit.
Check for drift without changing the packaged files with the first command.
For an upgrade, choose a published tag matching the CLI and review the diff.

```sh
mise run --raw sync:playwright-cli -- --check
mise run --raw sync:playwright-cli -- --ref v0.1.26
```

Omit `--ref` to restore the recorded revision. Add `--checkout /path/to/playwright-cli`
to use Git objects in a local clone offline. Sync replaces `references/`,
`UPSTREAM.md` and upstream license and notice files. Store local changes
outside those paths. The project test runner remains the source of truth
for its test suite.

## Browser Use

Use `browser:browser-use` in Codex. Install both [Browser Use](https://pypi.org/project/browser-use/)
for running Python on standard input and [Browser Harness](https://github.com/browser-use/browser-harness)
for strict daemon checks and desktop startup. Follow the
[connection guide](skills/browser-use/references/interaction-skills/connection.md)
to reuse an existing desktop or headless session.

Maintain the [skill](skills/browser-use/SKILL.md) and its references in
this plugin. The [source record](skills/browser-use/references/upstream.md)
identifies the upstream release used as the baseline. Keep the
[upstream MIT license](skills/browser-use/LICENSE) with the bundled material.
