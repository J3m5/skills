---
name: mise-scaffolding
description: Create a project from a team template, build a scaffold command with arguments or share checks across existing repositories without overwriting local edits.
metadata:
  required_tools:
    - mise
---

# Create a project or share a practice

First decide what the recipient should own after setup. Check the
[scaffolding cookbook](https://mise.jdx.dev/mise-cookbook/presets.html)
before designing a generator. It shows how to write a task. Your team
supplies the starter files and the copy operation.

Check the target version, active task sources and nested help. Compare
the same inputs in a disposable project before choosing a custom wrapper.

## Start a project

Compare a reviewed starter copy with an executable file task. A global
task under `tasks/scaffold/demo` can expose a destination with
[embedded Usage](../mise/references/usage.md). This example only prints the target.

```bash
#!/usr/bin/env bash
#MISE dir="{{cwd}}"
#USAGE arg "<destination>" help="New project directory"
set -eu
printf '%s\n' "$usage_destination"
```

Check help and a path containing spaces. For a real copy, refuse an
occupied destination, keep native locks, dotfiles and executable bits,
and verify in a fresh directory without the author checkout. Run a known
failing check and its repair. Keep the language, development tooling and
distribution target independently selectable.

## Share a rule

- For tool and environment defaults check [configuration includes](../mise/references/configuration.md),
  including pinned Git or OCI sources where supported. Check overrides,
  relative paths and lock ownership. Tasks have separate discovery.
- For runnable checks inspect [task discovery](https://mise.jdx.dev/tasks/task-discovery.html),
  `task_config.includes`, local task files and remote Git includes.
  An explicit list replaces the default directories and lower-priority
  lists in that directory. Preserve the needed directories and put local
  overrides last within the list. Verify which task wins.
  Compare with [task templates and extends](../mise/references/tasks.md#arguments-and-reusable-definitions).
  Verify experimental settings and immutable revisions. Test cold help,
  cached offline operation and a competing alias or reversed include order.
- Check `mise tasks ls --json`, `--tag`, `mise tasks info NAME` and
  `mise tasks validate`. Run the actual command on a broken file in a
  trusted fixture. Valid definitions can select a different owner.
- For a shared check in an existing project, try an explicit import
  and a reviewed, narrow diff. Verify the binding, local fixes and
  remaining callers before removal. A patch can apply to an unused file.

For partial ownership of a configuration file, check
[managed edits](../mise/references/dotfiles.md) before generating it.
