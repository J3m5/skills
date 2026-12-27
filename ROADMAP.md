# Tooling evaluation roadmap

The user should get a working native solution without having to name the
feature or correct an unnecessary implementation. Measure the result and
how the agent got there. A visible guide, a successful read and a correct
decision are separate observations.

## P0. Measure discovery

[Discovery study #3](https://github.com/J3m5/skills/issues/3) starts with
the [six cases](scripts/tooling-p0.json) and the [protocol](docs/tooling-evaluation.md).
The [first pass](docs/tooling-pilot.md) covered 48 fresh Codex sessions.
The [40 follow-up trials](docs/tooling-replication.md) covered Docker,
timers and nearby text lookups. Keep the existing
offline checks for packaging, examples, hooks and privacy. Live model
runs are opt-in. Repeat close calls before changing prompts or defaults.

Keep focused entry points for machine setup and project creation while
testing the official guide alongside them. Prefer the installed manual
for syntax. Keep ownership, cross-tool decisions and failure cases here.
Check whether descriptions help more than additional skill names.

## P1. Qualify the environment and upstream integration

- [Runner comparison #4](https://github.com/J3m5/skills/issues/4) selected
  the [standalone supervised worker](docs/tooling-runners.md#reverse-order-results)
  for opt-in read-only discovery. Keep the dedicated profile on its
  controller and run trials serially. Use native Codex CLI for trusted
  delegation and edit controls. Keep Harbor optional for batch accounting
  and fault tests. Check cleanup independently after scheduler failures.
  All eight matched answers found native features. Preview evidence and
  package version handling need independent checks in #6. Keep live
  runs out of automated checks.
- [Official integrations #5](https://github.com/J3m5/skills/issues/5)
  [tracks plugin changes](docs/tooling-maintenance.md#official-mise-integrations)
  on main and in releases. [Compare native capabilities](docs/tooling-maintenance.md#native-mise-coverage)
  with explicit local and official examples. Use the [native checks](#native-mise-workflows)
  to distinguish missing syntax from an execution or link problem. Use P0 to
  decide whether to adopt a released guide or remove overlapping text.
  Recheck names, trust and activation before recommending a change.
  Keep MCP optional and scoped to the project.

## P2. Verify real changes and regressions

[Integration suite #6](https://github.com/J3m5/skills/issues/6) depends
on the runner comparison and discovery baseline. Exercise fresh and
warm projects, staged changes and real failure recovery across mise, hk,
Arbitre, Usage and Pitchfork. Use containers for project checks and
disposable machines for login sessions, package sources and services.
Report paired regressions, runtime, usage and incomplete trials. Only
adopt a release gate after measuring repeatability and cost.

### Linux preview controls

Run `mise run --raw tooling:previews` separately from the standard checks.
Use Linux with Git, mise, APT, dpkg and systemctl. The
[tests](scripts/test_tooling_previews.py) exercise the local guide examples
in fresh Git projects, using the [Docker and timer fixtures](scripts/tooling-p0.json).
They require no model, account, network access or running user manager.

- **Packages.** A synthetic dpkg database and file-only APT index offer
  version 2.0. Compare a fresh machine, one with the engine at 1.0 and
  one with both packages installed. Simulate only the checked package
  operands. Preserve the staged source edit. Check that the wildcard
  would upgrade the engine and that APT rejects a literal `present` pin.
- **Timers.** Use an isolated home and an unreachable session bus.
  Check the five-minute schedule, service target and proposed unit
  changes. Only the timer should start. Hide systemctl and require the
  empty preview to be classified as skipped. Check the project and user
  unit directory for writes.

The negative control passes when it detects the skip. A skipped positive
test still leaves that capability unverified. These checks cover plans.
Use disposable VMs for installation, service activation and recovery.

### Disposable Ubuntu VM

Run `mise run --raw tooling:vm` on a Linux x86-64 host with Bash, Python 3, mise,
curl, QEMU for x86, qemu-img, xorriso, dpkg-deb, GnuPG and GNU coreutils.
Use an unprivileged account. The task runs separately from `check`.
Allow about 2 GiB of RAM and 2 GiB of temporary disk space. Software
emulation works without KVM. The VM has a 15-minute timeout.

The [host launcher](scripts/tooling_vm.sh) downloads the
[Ubuntu 24.04 minimal image](https://cloud-images.ubuntu.com/minimal/releases/noble/release-20261211/)
and [matching kernel](https://cloud-images.ubuntu.com/minimal/releases/noble/release-20261211/unpacked/).
Both digests were checked against Canonical's signed SHA256 manifests.
For an offline run, pass `--assets DIR` with these two files in one directory.

- `ubuntu-24.04-minimal-cloudimg-amd64.img`
- `ubuntu-24.04-minimal-cloudimg-amd64-vmlinuz-generic`

The launcher boots a temporary overlay without a network adapter. It
provides a read-only seed with the local mise executable, two guide
examples, a signed APT repository and the [guest script](scripts/tooling_vm_guest.sh).
Run the guest script only through the launcher. It changes packages and
services inside the VM. The signing key and host account stay outside.

- **APT.** Use data-only packages in place of Docker Engine and its CLI.
  Keep version 1.0 installed while 2.0 is available. Withhold the CLI
  archive and check that installation fails. Restore it and retry.
  Verify package versions, local edits, the source and keyring, then
  repeat the application and check the dpkg database.
- **User timer.** Enable a five-minute timer under a disposable account.
  Verify that the service stays inactive until requested. Trigger a
  deliberate service failure, repair the input and wait for the real
  timer to run the task successfully under that account.

A successful run reaches `VM: PASS` and powers off. No external repository,
Docker daemon or desktop session is involved.

### Disposable Git projects

Run `mise run --raw tooling:git` separately from `check`. The
[launcher](scripts/tooling_git.sh) uses Bubblewrap on Linux with user
namespaces, Git, system Python 3, a merged `/usr` and the Debian or
Ubuntu CA bundle. The task adds Arbitre, ShellCheck and Pitchfork to
the project tools for this invocation. Provision them before an offline run.
Usage is embedded in mise.

Each run starts a network-isolated container with read-only system files,
selected inputs and temporary storage. A private home outside shared
`/tmp` allows Arbitre to test read isolation. A failed sandbox check stops
the suite. The [workflow tests](scripts/test_tooling_git.py) use the
[Arbitre guide](plugins/tooling/skills/arbitre/references/integration.md)
and install the repository's hooks with `hk install --mise`. The fixture
aliases its CI task to `plugins:check` to exercise the existing
[outgoing revision check](scripts/check_outgoing.py) unchanged.

- **Commit.** Stage an invalid workflow expression and fix only the
  working file. Require the rule and location, preserve both versions,
  then commit a staged repair.
- **Task.** Reject an unknown event before execution. Compare a selected
  but skipped pull request job with a successful push job. Require the
  expected revision, event and job in the actual step output.
- **Push.** Send a failing branch to a local bare remote while another
  branch is checked out. Require exit status 7 from the step and an
  unchanged remote ref. Push the repair and verify the new ref. Compare
  the index, working edits, stash and worktree list after both attempts.
- **Services.** Start the dev web server in two same-named checkouts.
  Compare declarations, Pitchfork registrations, identifiers, ports,
  state paths, PIDs and HTTP bodies. Repeat with `--if-changed`, edit
  the serving directory, break the command and restore it. Verify the
  other checkout stays healthy through recovery and a named stop.

These local workflows use trusted synthetic inputs and no external actions.
The tests measure native integration. Agent discovery, delegated runs and
hosted CI remain separate evaluations.

### Native mise workflows

Run `mise run --raw tooling:native` on Linux x86-64 with the same
Bubblewrap prerequisites as the Git suite. The [four cases](scripts/test_tooling_native.py)
use private homes, Git checkouts and a network namespace with only loopback
services. The installed mise binary performs the operations. Synthetic npm
and GitHub Enterprise endpoints supply version metadata and guide contents.
This task runs separately from `check`.

- Compare a lock-only update with a breaking requirement change. Check
  preview bytes, both dependency ranges, the resolved version, lifecycle
  markers and the next plan.
- Evaluate a local shell without inputs. Check wrong selectors, missing
  offline preparation, command non-execution and explicit opt-out. The
  [warm flake experiment](docs/tooling-maintenance.md#prepared-flake-replay)
  needs downloads and stays outside the automated suite.
- Compare an ordinary skill update with a selector bump, inspect the lock
  and read the linked guide before and after each sync.
- Verify the builtin provider, version and path. Exercise local collisions,
  repeated instruction edits, pruning and refusal of an external guide link.

In the [full catalog replay](docs/tooling-evaluation.md#full-catalog-discovery),
all three sessions retrieved the mise guide and relevant reference.
Check answer accuracy against the native controls even when routing works.
Repeat the natural prompts across fresh profiles before revisiting skill
names or activation defaults.
