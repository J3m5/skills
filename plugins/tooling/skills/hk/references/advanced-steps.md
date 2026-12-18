# Interactions between steps

## Scope

`hk check --plan --why NAME --json` explains selection for a check.
Match the original hook, paths and flags. Test both a matching path and
one that should be excluded. A step without patterns can run even when
no files match. Explicit paths are relative to the invoking directory
since 2.8.2. `--files0-from` preserves exact filenames.

A list of positive profiles requires all of them. Use `profile_condition`
for alternatives. A child process's environment cannot enable a profile
for the parent. Conditions can execute commands even during planning.

`workspace_indicator` partitions jobs. `workspace_files` is relative to that
workspace, `files` to the rendered command directory. Keep hook-wide policy
at the root for subprojects. `HK_MISE=1` resolves the environment per step
directory and explicit step variables win. A builtin still needs its tool.
Structured argv preserves argument boundaries when `"{{files}}"` occupies
a separate element. Shell metacharacters in argv remain literal.

## Check the command with mixed inputs

When the plan selects the right files but the result is green, test a
failing file alone and alongside a passing peer with `HK_CACHE=0`. A single
`grep -q` over multiple files succeeds on the first match. A requirement
that every file pass needs per-file checks or a command that fails on any
violation. Test both file orders, preserve argument boundaries and propagate
failures. Recheck with caching enabled after a passing run and a one-file
edit. Selection, command semantics and cache invalidation can fail independently.

## Ordering and reuse

Locks coordinate overlapping selected files but cannot order competing
formatters or protect undeclared writes. Use `depends` for ordering and
`exclusive` for broader effects. Group children can run concurrently.
A successful check may predate a later fix to the same file.
[Since 2.14](https://github.com/jdx/hk/releases/tag/v2.14.0),
`recheck_after_fix = true` reruns affected checks at the end of a fixing
run. A partial formatter can also require `check_after_diff`.

For deterministic checks with `cache = true`, `cache_inputs` **replaces**
the selected files. Include source globs as well as configs, tool pins and
lockfiles. Compare with `HK_CACHE=0` for diagnosis. Validate custom commands
with step fixtures and `hk test --step NAME`. Fixture commands still execute
with the user's permissions.

See [configuration](https://hk.jdx.dev/configuration.html).
