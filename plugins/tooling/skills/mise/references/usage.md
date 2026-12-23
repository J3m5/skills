# Usage across task and CLI boundaries

Use the official `usage` skill for standalone KDL, parsers and generated
documentation. For a mise task, first locate its active definition with
`mise tasks info NAME`. Use the embedded spec in that definition and keep
one owner for argument parsing. A separate Usage executable is optional
for running these tasks. Its release can differ from mise's embedded parser.

## Expose a revision parameter

When a variable becomes a user option, keep the old fallback in the
embedded parser. For an executable file task, put these lines after the shebang.

```bash
#USAGE flag "--ref <ref>" help="Revision to check" env="REV"
#USAGE complete "ref" run="git for-each-ref --format='%(refname:short)' refs/heads refs/tags"
```

Read `"${usage_ref:-}"` and preserve the task's previous default when
absent. Check help, the fallback alone, a valid flag overriding a stale
variable, a missing value and an unknown revision. Verify completions
separately. For trusted revisions see [temporary worktrees](tasks.md#check-a-git-revision).
Use `mise run --raw` to connect streams such as multi-line hook input
directly. The task setting `raw_args` controls argument parsing.

## Exercise the actual task

For an executable `mise-tasks/greet` in a disposable project with a trusted
mise.toml, try this minimal example.

```bash
#!/usr/bin/env bash
#USAGE flag "--style <style>" default="friendly" help="Greeting style" {
#USAGE   choices "friendly" "formal"
#USAGE }
#USAGE arg "<name>" help="Person to greet"
set -eu
printf '%s|%s\n' "$usage_style" "$usage_name"
```

Check help and accepted values before testing the refusal path.

```sh
mise run greet --help
mise run greet Ada
mise run greet --style formal 'Ada Lovelace'
mise run greet --style invalid Ada
```

Expect a friendly default, then `formal|Ada Lovelace` with the space intact.
The final call must fail before the script body runs. For a task with side
effects, use a harmless fixture and verify a marker remains absent. Quote
each expansion, avoid eval and keep secrets out of arguments and logs.

## Inspect parsing separately

If Usage 7.6.1 is selected, the same embedded comments can be inspected
without executing the script body.

```sh
usage lint mise-tasks/greet --quiet --warnings-as-errors
usage explain --file mise-tasks/greet --format json -- greet --style invalid Ada
```

Capture the exit status before decoding stdout. Require valid JSON, an
explicit null `refused` and an empty `errors` array for acceptance. In this
example the invalid choice produces a refusal string with exit status zero
and an empty errors array. Lint checks the spec, explain checks one argv,
and the mise invocation establishes behavior in the project's actual runtime.

When results disagree, compare tool versions, default values, environment
overrides, the exact working directory and who consumed the argument separator.
For a standalone script, inspect any sibling .usage.kdl override. For a
wrapper forwarding raw arguments, test the downstream parser directly.

## Keep environment ownership explicit

In a standalone Usage 7.6.1 spec, a command that reads an environment
variable directly can declare it inside its command block.

```kdl
env "DEMO_HOME" help="Local state directory" default_note=".demo"
```

Check the generated Markdown for the command's variable and default note.
The note documents a fallback. The application still implements it. Use a
flag's env binding when the variable supplies that flag's value. Use mise's
task environment when a project needs to supply a value to the process.
Check support in the embedded parser before moving standalone syntax into
a File Task. Keep secret values out of the specification and examples.

See [mise File Tasks](https://mise.jdx.dev/tasks/file-tasks.html) and
[Usage](https://usage.jdx.dev/).
