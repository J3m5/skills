#!/bin/bash
# This script changes system state. Only run inside the sealed disposable guest.
set -euo pipefail
[[ $(cat /sys/class/dmi/id/product_name) == skills-disposable ]]
[[ $(hostname) == tooling-check && $(ls /sys/class/net) == lo && -f /mnt/fixture.gpg ]]
[[ -b /dev/vda && -f /mnt/units.toml && "$0" == /mnt/guest.sh ]]
exec >/dev/ttyS0 2>&1
finish() {
    echo "VM: exit $1 at line $2"
    systemctl poweroff
}
trap 'finish "$?" "$LINENO"' EXIT
export LC_ALL=C DEBIAN_FRONTEND=noninteractive MISE_OFFLINE=1 MISE_AUTO_INSTALL=0
echo "VM: started $(date -u)"
install -m 755 /mnt/mise /usr/bin/mise
mise --version
useradd -m -s /bin/bash runner
uid=$(id -u runner)
runner_home=$(getent passwd runner | cut -d: -f6)
loginctl enable-linger runner
systemctl start "user@$uid.service"
as_runner() {
    runuser -u runner -- env HOME="$runner_home" XDG_RUNTIME_DIR="/run/user/$uid" \
        DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" MISE_OFFLINE=1 MISE_AUTO_INSTALL=0 "$@"
}
ctl() { as_runner systemctl --user "$@"; }
work=/srv/example
audit=dev.mise.audit.service
timer=dev.mise.audit-timer.timer
mkdir -p "$work"
cd "$work"
cat /mnt/units.toml > mise.toml
printf '\n[tasks.audit]\nrun = "sh audit.sh"\n' >> mise.toml
cat > audit.sh <<'EOF'
set -eu
if test -f inject; then
    echo failed > failed
    exit 42
fi
echo "user=$(id -un)" >> successful
EOF
echo 'local edits retained' > notes
touch inject
chown -R runner:runner "$work"
sha256sum audit.sh notes mise.toml >/run/project.sha256
as_runner mise trust "$work/mise.toml"
as_runner mise bootstrap linux systemd-units apply --dry-run > /run/preview
cat /run/preview
grep -Fq "enable $timer" /run/preview
grep -Fq "stop $audit" /run/preview
test ! -e "$runner_home/.config/systemd/user/$timer"
test ! -e failed
test ! -e successful
# Avoid a calendar boundary while checking for premature starts.
if (( $(date +%s) % 300 > 250 )); then sleep 51; fi
as_runner mise bootstrap linux systemd-units apply --yes
ctl is-enabled "$timer"
ctl is-active "$timer"
test "$(ctl show -p Unit --value "$timer")" = "$audit"
test "$(ctl show -p ActiveState --value "$audit")" = inactive
test "$(ctl show -p UnitFileState --value "$audit")" = static
test ! -e failed
test ! -e successful
test -z "$(ctl show "$timer" -p LastTriggerUSec --value)"
ctl show "$timer" -p NextElapseUSecRealtime -p LastTriggerUSec
echo "VM: timer armed without immediate service start"
if ctl start "$audit"; then echo "unexpected success"; exit 1; fi
test -e failed
test "$(ctl show -p Result --value "$audit")" = exit-code
test ! -e successful
rm inject
echo "VM: service failed as expected, input repaired, waiting for calendar trigger"

cd /root
mkdir /opt/fixture
cp /mnt/archive/* /opt/fixture/
install -m 644 /mnt/fixture.gpg /etc/apt/keyrings/fixture.gpg
echo 'deb [signed-by=/etc/apt/keyrings/fixture.gpg] file:/opt/fixture ./' > /etc/apt/fixture.list
cat > /etc/apt/apt.conf.d/99fixture <<'EOF'
Dir::Etc::sourcelist "fixture.list";
Dir::Etc::sourceparts "-";
Acquire::Languages "none";
EOF
sha256sum /etc/apt/fixture.list /etc/apt/keyrings/fixture.gpg > /run/owner.sha256
apt-get update
apt-cache policy skills-fixture
apt-cache policy skills-fixture | grep -q 'Candidate: 2.0'
mkdir packages
cd packages
printf '[bootstrap.packages]\n"apt:skills-fixture" = "1.0"\n' > mise.toml
apply() { mise bootstrap packages apply --manager apt --yes "$@"; }
version() { dpkg-query -W -f='${Version}' "$1"; }
mise trust "$PWD/mise.toml"
apply
test "$(version skills-fixture)" = 1.0
echo 'local edits retained' >/usr/share/skills-fixture/local
echo 'VM: APT installed engine 1.0'
cp /mnt/packages.toml mise.toml
mise trust "$PWD/mise.toml"
apply --dry-run > /run/warm-plan
cat /run/warm-plan
grep -q ' -- skills-fixture-cli$' /run/warm-plan
mv /opt/fixture/skills-fixture-cli_2.0.deb /run/missing.deb
if apply > /run/failed-install 2>&1; then
    echo 'missing archive unexpectedly installed'
    exit 1
fi
if ! grep -Fq 'File not found - /opt/fixture/skills-fixture-cli_2.0.deb' /run/failed-install; then
    cat /run/failed-install
    exit 1
fi
test "$(version skills-fixture)" = 1.0
test ! -e /usr/share/skills-fixture-cli/version
if dpkg-query -W skills-fixture-cli >/dev/null 2>&1; then exit 1; fi
test -z "$(dpkg --audit)"
echo 'VM: missing archive rejected'
mv /run/missing.deb /opt/fixture/skills-fixture-cli_2.0.deb
apply
test "$(version skills-fixture)" = 1.0
test "$(version skills-fixture-cli)" = 2.0
test "$(cat /usr/share/skills-fixture-cli/version)" = 2.0
sha256sum /var/lib/dpkg/status >/run/status.sha256
apply
sha256sum -c /run/status.sha256
grep -qx 'local edits retained' /usr/share/skills-fixture/local
sha256sum -c /run/owner.sha256
test -z "$(dpkg --audit)"
echo 'VM: APT recovered, engine 1.0 preserved, CLI 2.0 installed, repeat unchanged'

cd "$work"
for ((i=0; i<190; i++)); do
    if test -s successful && [[ $(ctl show "$audit" -p ActiveState --value) == inactive ]]; then break; fi
    sleep 2
done
ctl show "$timer" -p LastTriggerUSec -p NextElapseUSecRealtime
ctl show "$audit" -p Result -p ExecMainStatus
test -n "$(ctl show "$timer" -p LastTriggerUSec --value)"
test "$(ctl show "$audit" -p ActiveState --value)" = inactive
test "$(ctl show "$audit" -p ExecMainStatus --value)" = 0
grep -qx 'user=runner' successful
test "$(ctl show "$audit" -p Result --value)" = success
sha256sum -c /run/project.sha256
ctl is-active "$timer"
ctl disable --now "$timer"
echo 'VM: recovered on real timer trigger'
echo 'VM: PASS'
