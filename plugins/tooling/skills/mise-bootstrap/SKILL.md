---
name: mise-bootstrap
description: Provision a workstation or remote machine, clone Git repositories, configure APT sources, install Docker Engine or plan a handoff from Ansible using mise.
metadata:
  required_tools:
    - mise
---

# Prepare a machine

Start from the desired state. Identify who already manages each resource
and inspect its current state. On an existing fleet, compare with the
current roles before proposing a handoff. Test on a fresh machine and on
one with an existing configuration. Do not have two managers write the
same resource.

Confirm the target version, active profiles and nested help. Inspect the
matching schema for declarative features before introducing a script.

## Choose a profile and scope

- Group related packages, files and services into [machine modules](https://mise.jdx.dev/bootstrap/modules.html).
  Check `config.<name>.toml` in global config or `mise.<name>.toml` in a
  project. Inspect selected environments and overrides. Deselecting a
  module leaves resources behind. Check what `unapply` actually removes.
- For one machine, check [bootstrap](https://mise.jdx.dev/bootstrap.html)
  and its resource subcommands. For a shell, inspect
  `[bootstrap.mise_shell_activate]` and test activation in a fresh
  interactive shell. Check login shell shims and noninteractive callers
  separately.
- For a fleet, check [remote inventory](https://mise.jdx.dev/bootstrap/remote.html)
  in `[bootstrap.remote.hosts]`, tags and per-host values. Distinguish
  configuring a machine from running a task on it. A remote dry run can
  connect over SSH, transfer the source tree and stage mise. Before sending
  anything, verify authorization, targets, source, exclusions and symlinks.
  Stage a minimal reviewed directory. Keep credentials and unrelated files out.
- For persistent fleet updates compare [pull mode](https://mise.jdx.dev/bootstrap/pull.html)
  with remote runs. A root service applies signed commits on a timer.
  Review the allowed signers, permissions and recovery path first.
- Check [accounts and groups](https://mise.jdx.dev/bootstrap/accounts.html),
  [SSH keys and client entries](https://mise.jdx.dev/bootstrap/ssh.html)
  and [host firewall](https://mise.jdx.dev/bootstrap/firewall.html)
  before writing access scripts. Keep a separate recovery channel.
  Test access changes on a disposable target.

## Restore repositories

Use [Git settings](https://mise.jdx.dev/bootstrap/git-config.html) for
global defaults and [repositories](https://mise.jdx.dev/bootstrap/repos.html)
for clone destinations. Preserve local identity overrides and private data.

```toml
[bootstrap.repos]
"~/src/demo" = { url = "https://example.org/team/demo.git", ref = "stable" }
```

- `mise bootstrap repos apply --dry-run` previews missing clones and ref
  selection. Omit `ref` to leave an existing checkout on its current commit.
  A configured `ref` can switch it. Repository `config` applies at clone
  time. Inspect existing local settings separately.
- `repos update` can clone missing repos and fast-forward existing branches.
  Check the intended remote, dirty worktrees and local-only refs first.
  A local status alone cannot prove remote freshness. Checking a ref
  may require network access.
- Recreate linked worktrees and unpushed branches from verified local
  evidence. A clone alone cannot recover them. Reuse each project's locked
  install and documented hook setup after review.

## Install Docker Engine or other system packages

On Debian or Ubuntu, compare the effective sources and signing keys
with [APT sources](https://mise.jdx.dev/bootstrap/packages/apt.html)
in `[bootstrap.apt.sources]`. A source named `docker` writes
`mise-docker.sources`. Another owner may already declare the same URI
in a differently named file. Inspect suite, component, architecture and
Signed-By. Stop at a plan on overlap until migration and rollback are tested.

Verify the repository URL, signing key and release against the vendor's
instructions. If Ansible owns the source and keyring, leave both there.
Only declare packages that no other manager owns. This example
covers the Docker Engine and CLI packages.

```toml
[bootstrap.packages]
"apt:docker-ce" = "latest"
"apt:docker-ce-cli" = "latest"
```

With `apply`, [`latest` accepts an installed version](https://mise.jdx.dev/bootstrap/packages/#version-pins).
Keep upgrades separate. A string such as `present` becomes a literal
version pin. APT can expand `*` to a newer version.

Review the source separately. Preview packages with
`mise bootstrap packages apply --manager apt --dry-run`. Check candidate
origins after refreshing metadata in a disposable machine. Compare fresh
and existing installations. Only missing packages should be selected.
Stop on an unexpected upgrade or removal. Verify service state and a
second plan after installation.

Use [services](https://mise.jdx.dev/bootstrap/services.html) for existing
units, [systemd user units](../mise/references/systemd.md) for a recurring job and
[daemons](../mise/references/daemons.md) for development processes. `[bootstrap.compose]`
manages Compose projects. Provision the engine separately.

## Check the plan

After reviewing the files and [trust boundary](../mise/references/trust.md), check the
installed version's help and inspect which resources the plan covers.

```sh
mise bootstrap plan --json --unprivileged --detailed-exitcode
```

On 2026.12.18 this returns 0 for no changes, 2 for changes and 1 for
an error or unknown state. Hooks can appear without affecting the status.
APT sources have no separate plan entry. Even after a clean plan, check
`mise bootstrap packages apply --manager apt --dry-run` in isolation
when changing sources.

The plan also omits tools, dotfiles, shell activation, user systemd units
and the bootstrap task. Use resource-specific previews or review
`mise bootstrap --dry-run` in isolation. Rendering can run commands.
Inspect [file ownership](https://mise.jdx.dev/bootstrap/files.html)
and modes for managed directories and files. For partially owned files
compare [dotfile edits](../mise/references/dotfiles.md).
