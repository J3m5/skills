# Tool identity and installation

## Find a tool by purpose

Use `mise search` for names and `mise registry --hide-aliased --json`
for shorthand and backend inventory. A search for a language can miss
a tool named after its implementation. Check `mise tool NAME` and the
upstream documentation for supported inputs, purpose, maintenance and
implementation language. Keep unknown fields explicit. Registry security
features can be merged across backends. Verify the selected artifact
before relying on a check. Task tags describe tasks, not registry tools.

## Identify the selected distribution

`mise registry <tool>` identifies a shorthand's backends. Compare the configured
request and the installed artifact with `mise ls <tool> --json` and
`mise where <tool>`. An executable can have a different name from its package.
An npm package without binaries can install successfully without creating shims.

Backend-qualified requests include `npm:pyright`, `cargo:starship`, `github:owner/repo`, and
`pypi:black`. Current documentation calls the Python CLI backend `pypi`. `pipx:`
remains supported, so existing entries need not be migrated. The two spellings
produce distinct tool identities and can have distinct install paths and lock entries.

Check the source before interpreting `latest`. For example, `pypi:owner/repo`
prefers GitHub releases and falls back to the default branch. An explicit
Git URL follows the default branch. Backend changes can alter the artifacts,
checksums and lock entries. Preview a requested switch with
`mise backends switch --dry-run <tool>`.

## Choose the intended scope

`install` provisions tools and can update locks. Installing an undeclared
version does not select it. `use` writes a [declaration](configuration.md)
and installs. `exec tool@version -- command` can install for one invocation.
Even an existing installation can run a `postinstall` marked `when = "always"`.
Linking local plugin code changes the implementation immediately, but leaves
already-built artifacts alone.

A lazy declaration is skipped by a bare install. Name the tool or use
`--include-lazy` to preinstall. Explicit backends use `lazy_bins` to identify
bootstrap shims. Repository tool stubs are outside ordinary install discovery.
First invocation can install the tool, or mise itself with a bootstrap stub.

`mise upgrade <tool>` respects the request. `--bump` can change it.
`--global` considers global/system requests independently of the project.
A broad upgrade can also advance [declared skills](agent-integration.md).
Global automatic updates can be asynchronous. Compare the actual process
version after the environment refresh. For mise itself, follow the owner
of the installation, such as a package manager or the standalone updater.

Under the experimental identity layout, two variants of one version can
coexist. `mise installs ls` shows them. `installs select` affects matching
unlocked requests machine-wide. A pinned project artifact retains its identity.

## Application dependencies

Experimental `[deps]` providers install project packages. A manager in `[tools]`
alone does not configure one. `mise deps install --list` shows tracked files.
`mise deps install PROVIDER --explain` returns nonzero for stale or inactive
providers too. Check required inputs before diagnosing an installer failure.

Provider freshness includes source contents, outputs and the effective
command. Custom source/output lists replace built-in defaults. Preserve
frozen-install requirements and the intended Python environment. A provider
may run ordinary installation even with a lockfile present.

See the [tool guide](https://mise.jdx.dev/dev-tools/) and
[lockfile rules](lockfiles.md).
