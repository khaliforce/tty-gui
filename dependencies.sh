#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
packages=$(./libexec/packages)
[[ -n $packages ]] || exit 0
mapfile -t missing <<<"$packages"
echo "Installing missing Debian packages: ${missing[*]}" >&2
umask 022
sudo apt-get update
sudo apt-get install -y --no-install-recommends --no-remove "${missing[@]}"
./libexec/packages --check
