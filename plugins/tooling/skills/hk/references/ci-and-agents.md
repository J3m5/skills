# CI and agent integration

## What the result covers

CI can validate and run `hk check --check --all` without registering hooks.
Fetch enough history for `--from-ref <base> --to-ref HEAD`. These flags
select paths but check current checkout contents. A changed shared config
can warrant broader coverage. Steps receiving `HK_FROM_REF` and `HK_TO_REF`
get the supplied refs and may need to compute their own merge base.

`--check` selects check commands. Custom checks can write files.
`--safe` rejects unknown or destructive declared effects. Declarations do
not constrain the actual filesystem, network or Pkl evaluation.
Review custom commands and their fallbacks before changing effects.

Read the final status and failure in `--format json` or the event sequence
in `--format jsonl`. A configuration failure can leave zero steps.
An empty diagnostics array can indicate a missing parser. Check raw output
and truncation. For CI integration, 2.15+ supports `--github-annotations`
and `--gitlab-code-quality PATH` alongside SARIF and JUnit reports.

Share overlapping file checks in a Pkl `Mapping<String, Step>`. Keep
index-only checks and stashing on pre-commit. Test a new path with spaces
and a staged failure repaired only on disk. Compare the index before and
after. Use `CommandSpec` to declare reviewed effects. Even a formatter in
check mode can load executable configuration and write temporary files.
Prefer an installed binary over a launcher that can install.

## Editor checks

In hk 2.17.0, `hk lsp` is experimental. Opening or saving a file can execute
matching check commands. Inspect the project's check steps and effects
before enabling it. Only saved content is checked. Confirm the check hook exists before
comparing the selected file with `hk check --plan --why NAME --json FILE`.
Inspect the step's
diagnostic_format and actual output. The editor sees working files.
Reproduce a commit failure against the staged snapshot separately.

## Host integration

`mise skills ls --json` reports tool-provided skills on disk. Check the
agent's catalog independently. For a requested sync, match the active hk
version and scope before linking. Publisher files belong to that installation.

`hk agent instructions`, `hk agent hooks` and `hk agent mcp` with
`--target codex` or `--target claude-code` print snippets for the selected
host. Registration is a separate choice.
The stop hook can run checks after unrelated tasks. Individual checks
need no persistent integration.

Test `hk agent stop-hook --target codex` with synthetic JSON on stdin.
In 2.17.0, inspect the JSON decision even on exit zero. A failing check
should block, a repaired file should yield `{}`, and `stop_hook_active`
set to true should prevent recursion. A missing check hook can also pass,
so verify a negative control before reporting coverage.

`hk mcp --root PATH` binds the stdio server to a project at startup.
Its `start_check` lacks the effect check of `start_safe_check` and
`start_safe_fix`. Confirm file scope, which defaults to all. A staged path
selection can still see working-tree contents.

See [agent support](https://hk.jdx.dev/agents.html) and
[continuous integration](https://hk.jdx.dev/ci.html).
