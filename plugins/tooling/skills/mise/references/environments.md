# Environment resolution

Run the tool by name when activation or shims select the project version. This applies inside mise tasks and in scripts or CI that already inherit the right environment. If unsure, compare `command -v <executable>`, `mise which <executable>` and the version printed by the direct command. A shim and the binary it dispatches to normally have different paths.

Activation updates the calling shell's PATH and project variables. A shim selects the tool for its working directory and supplies the project environment to that child. The shim cannot export variables into the parent shell. Use `mise exec -- <command>` for a process that needs the project environment but lacks it, or `mise exec <tool>@<version> -- <command>` for a one-off override. For a declared workflow, use `mise run <task>`.

Use `mise reshim` for newly installed executables missing a shim. It cannot displace an earlier
PATH entry or clear a shell's cached command location. Check `mise env --paths`
and the actual child process in the failing context. A compound shell command
can change directories without running an activation hook in between.

## Flake selection

For a reviewed local Nix flake, check `mise x --help` and the matching
[flake guide](https://mise.jdx.dev/dev-tools/backends/nix.html#project-flake).
The selector is experimental on 2026.12.18 and .20. Use
`MISE_EXPERIMENTAL=1` for the invocation. Preparation can download inputs
or build locally. A successful `mise nix eval --dev-shell --json` alone
does not ensure an offline shell is ready.

- On .20, `[flake]` with `shell = "default"` contributes the shell below
  the project's own tools and variables. A flake file alone does not opt in.
- `mise x --flake -- COMMAND` puts the selected shell first. Use
  `mise x --flake=.#ci -- COMMAND` for a named shell. Keep `--hook` off
  unless explicitly requested after review. It executes project code on the host.
- Compare `mise x --no-flake -- COMMAND` using the resolved executable,
  its version and a known variable. Check PATH order when both layers
  supply the same command. Record `command -v` and the version inside
  each invocation. mise can relocate flake binaries under its private
  Nix root. A hard-coded `/nix/store` path cannot prove selection.

## Values and files

`[env]` sets process variables. `[vars]` supplies template values without exporting
them. `false` unsets an env variable, so use a string for literal `"false"` or
`"0"`. `default` preserves a non-empty existing value. `required` checks a value
supplied by the environment or another config, and can include help text. It
cannot be combined with `value` or `default`. A missing required value fails
commands but only warns at an activated shell's prompt.

`_.file` loads env files. Missing matches are optional, and file values can replace
ambient variables. Files ending in `.json`, `.yaml` and `.toml` are structured
formats, while `.yml` is treated as dotenv. Values from those
structured files are literal unless `expand = true`. Directives that need
resolved tools use `tools = true`. Ordinary `[env]` resolves before tools.

`_.file` with `find_up` searches from the config root. Several names within
one entry favor the nearest directory and the later matching name there.
Separate entries search independently, so a parent's file can win.
Dotenv quoting depends on the consumer. Docker's `--env-file` can retain
quotes intended for mise.

`_.source` evaluates a script with Bash when computing the environment,
regardless of shebang. Scripts can prepend PATH entries. For a fallback
directory, `_.path` supports `position = "append"`. Inspect only the variable
needed in the affected child. A `MISE_*` setting in `[env]` can reach a
subprocess too late to configure the current invocation.

## Python virtualenvs

Use `_.python.venv` for existing environments or requested creation (`create = true`).
For uv projects, `python.uv_venv_auto` uses `"source"` or `"create|source"` and
requires an existing `uv.lock`. Its environment follows `UV_PROJECT_ENVIRONMENT`.
Preserve the project's existing environment owner instead of creating another
venv beside one uv manages. Creation is not package installation. `[deps.uv]`
or the package manager performs that separate step.

Activation applies in an activated shell, `mise exec` and tasks. Shims alone do
not put the venv on the shell's PATH. Verify `sys.executable` and `VIRTUAL_ENV`
in the affected process. A uv-created venv has no pip unless seeded. Do not infer
failure from pip's absence. Tool-dependent `UV_PYTHON` can select mise's interpreter
when uv otherwise chooses its own.

See [environment directives](https://mise.jdx.dev/environments/) and
[agent shells](agent-integration.md).
