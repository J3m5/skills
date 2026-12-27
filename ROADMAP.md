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
  on main and in releases. Review candidate revisions separately. Use P0 to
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
