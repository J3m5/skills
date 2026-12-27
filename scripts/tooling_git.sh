#!/usr/bin/env bash
# Keep the controller, Git credentials and host sockets outside the test.
set -euo pipefail

mounts=()
for name in mise hk arbitre shellcheck pitchfork; do
    binary=$(command -v "$name") || { echo "Missing tool: $name" >&2; exit 1; }
    mounts+=(--ro-bind "$(realpath "$binary")" "/tools/$name")
done
for file in hk.pkl hk/{marketplace,lib/Capability}.pkl \
    scripts/{check_outgoing.py,test_tooling_git.py,tooling_cases.py,tooling_fixture.py,tooling-p0.json} \
    plugins/tooling/skills/arbitre/references/integration.md; do
    mounts+=(--ro-bind "$file" "/src/$file")
done

# Arbitre treats /tmp as shared. Keep the private-file probe outside it.
exec bwrap --unshare-all --die-with-parent --new-session --clearenv \
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --ro-bind /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt \
    --proc /proc --dev /dev --tmpfs /private --tmpfs /tmp --tmpfs /work --chdir /work \
    --setenv HOME /private --setenv PATH /tools:/usr/bin:/bin \
    --setenv MISE_OFFLINE 1 --setenv MISE_AUTO_INSTALL 0 \
    --setenv MISE_TRUSTED_CONFIG_PATHS /work:/private/.local/state/mise/run-at \
    "${mounts[@]}" python3 -B /src/scripts/test_tooling_git.py
