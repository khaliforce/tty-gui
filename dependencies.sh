#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
packages=$(./libexec/packages.sh)
umask 022
updated=false
if [[ -n $packages ]]; then
    mapfile -t missing <<<"$packages"
    echo "Installing missing Debian packages: ${missing[*]}" >&2
    sudo apt-get update
    updated=true
    sudo apt-get install -y --no-install-recommends --no-remove "${missing[@]}"
    ./libexec/packages.sh --check
fi

# Alhangeul is distributed by the upstream project, outside Debian's archive.
if command -v Alhangeul >/dev/null; then exit 0; fi
version=0.1.5
arch=$(dpkg --print-architecture)
case $arch in
    riscv64) echo 'Skipping Alhangeul on riscv64.'; exit 0 ;;
    amd64) digest=d4e499d1bbb863d60eb2a1ca4cbf2aad1f4525ec39871c83c393e8755732f173 ;;
    arm64) digest=3d3448ae99671523a2c65a8f8c3775e16c9b58b5e6fda6b4dc2d093428986ef4 ;;
    *) echo "No Alhangeul package for $arch." >&2; exit 1 ;;
esac
base=https://github.com/postmelee/alhangeul-tauri/releases/download
tmp=$(mktemp -d /var/tmp/tty-gui.XXXXXXXX)
deb=$tmp/alhangeul.deb
trap 'if [[ -f $deb ]]; then unlink "$deb"; fi; rmdir "$tmp"' EXIT
echo "Downloading Alhangeul $version ($arch) from GitHub Releases." >&2
curl --fail --silent --show-error --location --proto '=https' --retry 2 \
    "$base/v$version/Alhangeul_${version}_${arch}.deb" -o "$deb"
printf '%s  %s\n' "$digest" "$deb" | sha256sum --check -
chmod 755 "$tmp"
if [[ $updated == false ]]; then sudo apt-get update; fi
sudo apt-get install -y --no-install-recommends --no-remove "$deb"
