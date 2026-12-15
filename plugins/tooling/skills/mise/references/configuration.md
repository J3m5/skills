# Configuration ownership

Inspect `mise config ls` in the target directory and the relevant config before
writing. Global personal defaults normally live in `~/.config/mise/config.toml`.
XDG/MISE overrides and symlinks can change the actual destination.

`mise use` normally writes the lowest-precedence file in the nearest directory
with a supported config, for example `mise.toml` rather than `mise.local.toml`.
It can therefore modify an ancestor's config. In the home directory it targets
global config. Use `mise use --path <file> <tool>@<version>` when a particular
file is required, `-g` for requested user-global defaults, or `--env local` for
a local override. Inspect the resulting diff and effective selection.

`mise config get <key>` reads one file, not the entire merged configuration.
Use `mise settings get <key>` for an effective setting and
`mise settings ls --json-extended` when its source matters. `mise settings set`
writes globally by default. Use `--local` for a project setting.
`mise config --tracked-configs` lists tracked files. Ordinary `config ls` lists
files in use.

Global tool writes can follow `settings.write_targets.tools` into a loaded
`conf.d` fragment. Existing declarations stay in their declaring file. An update
spanning several global files requires `--path`. Do not assume `use -g` writes
`config.toml` merely because that is the usual default.

`mise config explain [KEY] --file PATH --json` describes keys,
flags unknown/deprecated keys and reads plain TOML even when config loading fails.
It explains one file, not the effective merged value. Global `config.override.toml`
and environment-specific override files outrank project config. Inspect them when
project edits seem ineffective. Do not introduce a global override for one project.
`--override` explicitly targets them. `MISE_GLOBAL_CONFIG_FILE` disables their loading.

## Roots and overlays

For requested formatting, `mise fmt` rewrites configs in the current directory.
`--all` expands to every loaded config, including ancestors/global files.
Use `mise fmt --check` for a non-writing CI check, or `mise fmt --stdin` to
preview one document. The formatter writes TOML 1.1 syntax. Check other consumers
before adopting its output in a shared file. Formatting does not validate task
behavior. Use `mise tasks validate` for task-definition diagnostics.

`conf.d` folders are self-contained config roots, including relative paths and
task working directories. Check the root of a symlinked fragment before editing.
Local `include` paths resolve from the including file. Included values rank below
its own values and share its root and lockfile. Includes cannot nest or declare
`[settings]` or `[tasks]`. Task catalogs use `task_config.includes` instead.
Remote includes follow the including file's trust and cache. Paranoid mode
requires an immutable commit or digest and refuses local includes.

Git and OCI sources can pin content. A ZIP URL can change under the same name.
Review trust and the refresh policy before adopting a remote include.
Discovery settings such as `env` and `ceiling_paths` belong in `.miserc.toml`
or supported environment overrides. Check `.miserc.local.toml` for a
checkout-specific selection. The same working directory under different
`--env` selections can load different files.

## Saved vars

`[vars]` feeds templates, not the process environment. `mise vars prompt` asks
for missing per-machine answers. `mise vars prompt NAME=VALUE` saves without a
terminal, and `mise vars unset NAME` forgets one. Answers are stored in
`$MISE_STATE_DIR/vars.toml`, keyed by name across projects, rather than in config.
Inspect the resolved value and its source before replacing a saved answer.
Only prompt commands ask. Ordinary tasks use saved values/defaults or fail for
missing required values. `bootstrap --dry-run --prompt-vars` still saves answers.

Use [the configuration guide](https://mise.jdx.dev/configuration.html)
for file precedence and [environments](environments.md) for process values.
