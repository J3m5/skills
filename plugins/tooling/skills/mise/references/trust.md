# Scope and effects

## Trust and safe inspection

Use a trusted binary ahead of checkout-controlled paths. Follow the
[agent preflight](../SKILL.md) before project lookup. If it fails, check
the binary and its version outside the project. Ask the user to resolve
the blocker before executing project commands.

With explicit agent trust, CI and a nested invocation do not grant trust.
Use `mise trust --show` to identify the affected file, inherited configs
and symlink targets. Report the exact untrusted path. Never grant trust
for the user or fall back to an unguarded invocation.

Inspect tasks and templates before running them. Even a preview can run
commands. A shim or `mise exec` can install a missing lazy tool despite
`MISE_AUTO_INSTALL=0`. If installation is outside the authorization already
given, ask first. Inspect names and paths without printing secret values.

`MISE_SAFE=1` is useful for reading unreviewed config to resolve versions. It
skips project env/vars/settings, source scripts and other command-bearing
features, and refuses tasks, daemons, secrets and project diagnostic execution.
Even in safe mode, locking can write and installation can
run tool build scripts. Use a preview when the request is inspection only.
Paranoid mode is global-only. It accepts selected categories
(`config`, `env_files`, `plugins`, `provenance`) as well as a boolean. Its
`env_files` category requires separate content-bound trust for dotenv/source
files. Changing them invalidates trust. Diagnose the applicable category and
file instead of assuming that trusting mise.toml covers every loaded file.

## Requested command restrictions

Use task properties or matching `--deny-*`/`--allow-*` flags in the intended
scope. Allow lists turn on the corresponding restriction. Settings, task rules
and flags combine rather than one always replacing the others. Task paths are
relative to the task directory, CLI paths to the invocation directory. Linux
allowed paths must already exist. Granting their parent widens access.

File and network restrictions apply on Linux/macOS,
not Windows. Environment filtering applies on all three. Per-host `allow_net`
is unsupported and errors on Linux/macOS, so it is not a working host allowlist.
Environment filtering also drops config `[env]` values unless allowed. Use
`cache.env` for values that affect outputs. Experimental `pass_through_env`
passes values without including them in the cache key and is not itself a filter.

## Evaluation and diagnostics

Inspect inherited configuration and script inputs before assuming that
a preview is passive. `mise doctor project` runs project-defined commands.
`bootstrap --dry-run --prompt-vars` can save answers. Even a dry-run cache
explanation can execute `cache.command_inputs`. Check the intended scope
before bootstrapping a machine or changing global settings.

For a failed prerequisite, separate installation issues (`mise doctor`)
from project checks (`mise doctor project`). A higher-precedence project
check replaces the entire earlier definition, including its working
directory. A blocked dependent may never have executed. Inspect the first
failed prerequisite before repeating the entire chain.

## Task secrets

The experimental fnox integration uses trusted project `[secrets.fnox]`
configuration. Global and system declarations are ignored. Inspect key
names and grants with `mise secrets ls` and validate the affected tasks.

A task grant covers the task's command and its children. Separate mise
dependencies and subtasks need their own grants. `mise exec` replaces mise,
so its output does not receive task redaction. Avoid printing values to
verify access. See also [MCP resources](agent-integration.md) and
[configuration trust](https://mise.jdx.dev/security.html).
