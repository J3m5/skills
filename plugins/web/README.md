# Modern Web Guidance

Invoke the [skill](skills/modern-web-guidance/SKILL.md) with
`$web:modern-web-guidance` in Codex or `/web:modern-web-guidance` in Claude Code.
It stays out of the automatic skill catalog in both clients.

The [upstream CLI](https://github.com/GoogleChrome/modern-web-guidance)
requires Node.js 22+. Install it once with
`mise use --global npm:modern-web-guidance@latest` or use the npx fallback.
The CLI supplies the guides. Pass `--telemetry=false` even on fallback calls.
Fetching a missing npm package requires network access.

Run `mise run --raw web-test` to check the installed CLI with synthetic files.
Run `mise run --raw plugin-test` from the marketplace repository to check the
packaged skills with an isolated Codex CLI and a local model stub.
