#!/bin/bash
set -euo pipefail

# Package names are fixed here. File names and URLs never reach APT.
core=(xinit xserver-xorg-core xserver-xorg-input-libinput xauth x11-utils x11-xkb-utils
      dbus-daemon openbox ibus ibus-hangul ibus-gtk3 ibus-gtk4 fonts-noto-cjk
      zenity util-linux python3 curl ca-certificates)
router=(file python3-gi gir1.2-gtksource-5)
web=(firefox-esr)
pdf=(evince)
image=(loupe)
office=(libreoffice-writer libreoffice-calc libreoffice-impress libreoffice-draw
        libreoffice-math libreoffice-gtk3 libreoffice-l10n-ko)
text=(gnome-text-editor)
video=(totem gstreamer1.0-plugins-good gstreamer1.0-libav)

packages=("${core[@]}" "${router[@]}" "${web[@]}" "${pdf[@]}" "${image[@]}"
          "${office[@]}" "${text[@]}" "${video[@]}")

declare -A installed=()
while read -r package status; do
    if [[ $status == installed ]]; then installed[$package]=1; fi
done < <(dpkg-query -W -f='${Package} ${db:Status-Status}\n' "${packages[@]}" 2>/dev/null)

missing=()
for package in "${packages[@]}"; do
    if [[ ! -v installed[$package] ]]; then missing+=("$package"); fi
done
(( ${#missing[@]} )) || exit 0
if [[ ${1-} == --check ]]; then
    echo "Missing Debian packages: ${missing[*]}" >&2
    exit 1
fi
printf '%s\n' "${missing[@]}"
