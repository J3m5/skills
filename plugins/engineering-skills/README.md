# Engineering Skills

See the [marketplace instructions](../../README.md) to install the plugin
and the [0.7.0 migration notes](CHANGELOG.md#070) to update existing setups.

For existing local Chromium tabs, use Browser Harness when native access is
unavailable. Use Playwright for repeatable test workflows.

For explicit invocation in Codex CLI, use `$engineering-skills:<skill-name>`.
The skill picker also supports linked selections.

## Playwright CLI

Install the executable using the [Playwright CLI guide](https://playwright.dev/agent-cli/introduction).
In Codex, use `engineering-skills:playwright-cli`.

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

## Browser Harness

Install the Browser Harness CLI through the [upstream setup guide](https://github.com/browser-use/browser-harness).
Use `engineering-skills:browser-harness` in Codex. It runs the upstream CLI
directly and passes Python on standard input.

Maintain the [skill](skills/browser-harness/SKILL.md) and its references in
this plugin. The [source record](skills/browser-harness/references/upstream.md)
identifies the upstream release used as the baseline. Keep the
[upstream MIT license](skills/browser-harness/LICENSE) with the bundled material.

## Modern Web Guidance

Select the [skill](skills/modern-web-guidance/SKILL.md) in Codex or type
`$engineering-skills:modern-web-guidance` to invoke it explicitly. It stays
out of the automatic skill catalog.

The [upstream CLI](https://github.com/GoogleChrome/modern-web-guidance)
requires Node.js 22+. Install it once with
`mise use --global npm:modern-web-guidance@latest` or use the npx fallback.
The CLI supplies the guides. Pass `--telemetry=false` even on fallback calls.
Fetching a missing npm package requires network access.

Run `mise run --raw web-test` to check the installed CLI with synthetic files.
Run `mise run --raw plugin-test` from the marketplace repository to check the
packaged skills with an isolated Codex CLI and a local model stub.

## GitLab CLI and CI

Use the [official GitLab CLI skill](https://docs.gitlab.com/cli/skills/install/)
in each GitLab repository that needs it. Run `glab skills get glab` to inspect
the skill shipped with the active CLI, or `glab skills install glab` for a new
project installation. Check for an existing skill first. After a CLI change,
compare against the new bundled file. The [update command](https://docs.gitlab.com/cli/skills/update/)
can also overwrite the user-level copy.

This plugin supplies [gitlab-ci-skill](skills/gitlab-ci-skill/SKILL.md) for
pipeline authoring and diagnosis. For project-only use, disable the plugin
entry for this skill and install the skill directory under `.agents/skills/`
in the target repository. Standalone installations use `$gitlab-ci-skill`
in place of the plugin-qualified name in the suggested prompt.
Codex stops discovery at nested repository roots.
Use a locally ignored link per checkout when sharing a managed copy. Keep
one active provider per skill name.

Run `mise run --raw gitlab-test` to exercise the verification script and
discovery. Integration tests use installed tools when available and report
skips. Set `GLAB_BIN` and `GLCI_BIN` to test specific executable paths.
The tests use synthetic repositories and never submit a pipeline.

The [GitLab CI Skill upstream revision](https://gitlab.com/gitlab-org/ci-cd/gitlab-ci-skill/-/tree/c3fb60fa982cf5db3510b8b65300a0f23a3c6e34)
supplies the MIT license, both shell scripts in `scripts/` and
`tests/verify-auto.sh`. Update these together after reviewing the diff.
The entrypoint, references and Python tests are maintained here.
