#!/usr/bin/env bash
# Host side. Only the guest runs APT and talks to a systemd user manager.
set -euo pipefail
umask 077
export LC_ALL=C
if [[ $EUID -eq 0 ]]; then
    echo "Run the host launcher as an unprivileged user." >&2
    exit 1
fi
root=$(mktemp -d)
root=$(realpath "$root")
# The overlay, seed and signing home exist only for this run.
cleanup() {
    gpgconf --homedir "$root/keys" --kill gpg-agent || true
    rm -rf -- "$root"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
seed=$root/seed
mkdir -p "$seed/archive" "$root/keys"
# Pin the disk and kernel to the same signed Ubuntu cloud image release.
release=https://cloud-images.ubuntu.com/minimal/releases/noble/release-20261211
image=ubuntu-24.04-minimal-cloudimg-amd64.img
linux=ubuntu-24.04-minimal-cloudimg-amd64-vmlinuz-generic
assets=$root
if [[ -n ${1:-} ]]; then
    assets=$(realpath "$1")
else
    curl -q --fail --silent --show-error --max-time 240 "$release/$image" -o "$root/$image"
    curl -q --fail --silent --show-error --max-time 90 "$release/unpacked/$linux" -o "$root/$linux"
fi
(
    cd "$assets"
    sha256sum --check <<EOF
998917f30f02a11770923b651ee0b8526b54096b375981b4b3d1fbf232e59b60  $image
83c9ad01c3198d234cdf451e416bb10f969c369b04855be1b5bcf9133b0c13cd  $linux
EOF
)
base=$assets/$image
kernel=$assets/$linux
export GNUPGHOME=$root/keys
mise_path=$(realpath "$(command -v mise)")
"$mise_path" --version
cp "$mise_path" "$seed/mise"
cp "$(dirname "$0")/tooling_vm_guest.sh" "$seed/guest.sh"
printf 'instance-id: tooling-check\nlocal-hostname: tooling-check\n' > "$seed/meta-data"
printf 'version: 2\nethernets: {}\n' > "$seed/network-config"
cat > "$seed/user-data" <<'EOF'
#!/bin/bash
set -eu
exec >/dev/ttyS0 2>&1
echo "VM: cloud-init ready"
trap 'echo "VM: setup failed"; systemctl poweroff' ERR
mount -o ro -L cidata /mnt
systemd-run --unit=tooling-check --property=StandardOutput=journal+console /bin/bash /mnt/guest.sh
EOF

python3 -B scripts/tooling_fixture.py vm-examples "$seed"

# Build tiny data-only packages. The disposable signing key never enters the guest.
gpg --no-options --batch --pinentry-mode loopback --passphrase '' --quick-generate-key 'Fixture <fixture@example.org>' ed25519 sign 1d
gpg --batch --export > "$seed/fixture.gpg"
build_package() {
    local package=$1 version=$2 src="$root/$1-$2" deb="$1_$2.deb"
    mkdir -p "$src/DEBIAN" "$src/usr/share/$package"
    printf 'Package: %s\nVersion: %s\nArchitecture: all\nMaintainer: Test <dev@example.org>\nDescription: Synthetic package\n' "$package" "$version" > "$src/DEBIAN/control"
    echo "$version" > "$src/usr/share/$package/version"
    chmod 755 "$src" "$src"/{DEBIAN,usr,usr/share,"usr/share/$package"}
    chmod 644 "$src/DEBIAN/control" "$src/usr/share/$package/version"
    dpkg-deb --build --root-owner-group "$src" "$seed/archive/$deb"
    {
        cat "$src/DEBIAN/control"
        echo "Filename: $deb"
        echo "Size: $(stat -c %s "$seed/archive/$deb")"
        echo "SHA256: $(sha256sum "$seed/archive/$deb" | cut -d' ' -f1)"
        echo
    } >> "$seed/archive/Packages"
}
build_package skills-fixture 1.0
build_package skills-fixture 2.0
build_package skills-fixture-cli 2.0
(
    cd "$seed/archive"
    printf 'Origin: Fixture\nDate: %s\nSHA256:\n %s %s Packages\n' "$(date -Ru)" "$(sha256sum Packages | cut -d' ' -f1)" "$(stat -c %s Packages)" > Release
    gpg --batch --clearsign --output InRelease Release
)
xorriso -as mkisofs -quiet -V cidata -J -r -o "$root/seed.iso" "$seed"
qemu-img create -f qcow2 -F qcow2 -b "$base" "$root/guest.qcow2"
cd "$root"
# Retain the guest failure context instead of the subsequent shutdown messages.
guest_error() {
    sed -n '/^VM: started/,/^VM: exit /p' serial.log | tail -n 25 >&2
}
trap guest_error ERR
timeout -k 15s 15m qemu-system-x86_64 -accel tcg -cpu max -smp 2 -m 1280 -no-reboot \
    -kernel "$kernel" -append "root=/dev/vda1 ro console=ttyS0 panic=-1 systemd.mask=systemd-networkd-wait-online.service" \
    -smbios type=1,product=skills-disposable -nodefaults \
    -display none -monitor none -serial stdio -nic none \
    -drive file=guest.qcow2,if=virtio,format=qcow2 \
    -drive file=seed.iso,if=ide,index=2,media=cdrom,format=raw,readonly=on \
    -device virtio-rng-pci | tee serial.log | grep --line-buffered -aE '^VM:|^NextElapse|^LastTrigger|^ExecMain|^Result=|^E:|^W:'
grep -aq '^VM: PASS' serial.log
grep -aq '^VM: exit 0 ' serial.log
echo "Verified VM shutdown after ${SECONDS}s"
