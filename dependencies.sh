#!/bin/bash
set -eu
sudo apt-get update
sudo apt-get install --no-install-recommends \
  xinit xserver-xorg-core xserver-xorg-input-libinput xauth x11-utils x11-xkb-utils \
  dbus-daemon openbox ibus ibus-hangul ibus-gtk3 ibus-gtk4 fonts-noto-cjk zenity \
  firefox-esr evince loupe gnome-text-editor python3-gi gir1.2-gtksource-5 libreoffice-writer libreoffice-calc libreoffice-impress \
  libreoffice-draw libreoffice-math libreoffice-gtk3 libreoffice-l10n-ko totem gstreamer1.0-plugins-good \
  gstreamer1.0-libav file python3 util-linux
