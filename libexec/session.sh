#!/bin/bash
set -euo pipefail
if [[ ${1-} != --private-bus ]]; then
    # Keep helper processes in this session and reap lingering D-Bus helpers.
    setsid dbus-run-session -- "$0" --private-bus &
    bus=$!
    cleanup() {
        kill -TERM -- "-$bus" 2>/dev/null || return 0
        for i in {1..10}; do
            kill -0 -- "-$bus" 2>/dev/null || return 0
            sleep .05
        done
        kill -KILL -- "-$bus" 2>/dev/null || true
    }
    trap cleanup EXIT
    trap 'exit 1' HUP INT TERM
    wait "$bus"
    exit 0
fi
root=$(dirname "$(dirname "$(readlink -f "$0")")")
data=${XDG_DATA_HOME:-$HOME/.local/share}
app=$TTY_GUI_APP
arg=$TTY_GUI_ARG
cd "$TTY_GUI_DIR"
unset TTY_GUI_APP TTY_GUI_ARG TTY_GUI_DIR
export XDG_SESSION_TYPE=x11 GDK_BACKEND=x11 MOZ_ENABLE_WAYLAND=0
export GVFS_DISABLE_FUSE=1
export GTK_IM_MODULE=ibus XMODIFIERS=@im=ibus
setxkbmap -layout kr -variant kr104
openbox --config-file "$root/config/openbox.xml" --sm-disable &
wm=$!
finish() {
    kill "$wm" 2>/dev/null || true
    wait "$wm" 2>/dev/null || true
    ibus exit 2>/dev/null || true
}
trap finish EXIT
for i in {1..50}; do
    if xprop -root _NET_SUPPORTING_WM_CHECK | grep -q 'window id'; then break; fi
    sleep .05
done
kill -0 "$wm"
ibus-daemon --daemonize --xim --panel=disable
for i in {1..30}; do
    if ibus engine hangul 2>/dev/null; then break; fi
    sleep .1
done
case "$app:$arg" in
    tty-open:|hwp:|text:|pdf:|image:|video:|office:--open)
        picker=(--file-selection --filename="$PWD/" --width=920 --height=640)
        case "$app" in
            tty-open) picker+=(--title="Open file") ;;
            pdf) picker+=(--title='Open PDF' '--file-filter=PDF | *.pdf *.PDF') ;;
            image)
                picker+=(--title='Open image'
                    '--file-filter=Images | *.jpg *.JPG *.jpeg *.JPEG *.png *.PNG *.webp *.WEBP *.gif *.GIF *.bmp *.BMP *.svg *.SVG *.tif *.tiff *.avif *.heic'
                    '--file-filter=All files | *') ;;
            text) picker+=(--title='Open text or source code') ;;
            hwp)
                picker+=(--title='Open HWP or HWPX'
                    '--file-filter=HWP / HWPX | *.hwp *.HWP *.hwpx *.HWPX'
                    '--file-filter=All files | *') ;;
            office) picker+=(--title='Open document') ;;
            video) picker+=(--title='Open video') ;;
        esac
        arg=$(zenity "${picker[@]}") || { rc=$?; if (( rc == 1 )); then exit 0; fi; exit "$rc"; }
        if [[ $app == tty-open ]]; then
            if ! app=$("$root/libexec/route.py" "$arg" 2>&1); then
                zenity --error --no-markup --text="$app"
                exit 1
            fi
        fi
        ;;
esac
case "$app" in
    edge) microsoft-edge-stable --ozone-platform=x11 --new-window "$arg" ;;
    web)
        profile="$data/web/firefox"
        mkdir -p "$profile"
        firefox-esr --no-remote --profile "$profile" "$arg" ;;
    text)
        if [[ $arg == --new ]]; then
            gnome-text-editor --standalone
        else
            gnome-text-editor --standalone "$arg"
        fi ;;
    hwp)
        if [[ $arg == --new ]]; then
            Alhangeul
        else
            Alhangeul "$arg"
        fi ;;
    pdf) evince "$arg" ;;
    image)
        # Glycin runs image decoders in Bubblewrap, which rejects ambient capabilities.
        setpriv --inh-caps=-all --ambient-caps=-all loupe "$arg" ;;
    office)
        profile="$data/tty-gui/libreoffice"
        mkdir -p "$profile/user"
        settings=$profile/user/registrymodifications.xcu
        if [[ ! -e $settings ]]; then
            install -m 600 "$root/config/odf.xcu" "$settings"
        fi
        [[ -n $arg ]] || arg=--writer
        uri=$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).resolve().as_uri())' "$profile")
        # Only use the locally tested C906 UNO bridge with the exact matching packages.
        bridge="$HOME/.local/opt/tty-gui/lo-riscv64"
        if [[ $HOSTTYPE == riscv64 && -r $bridge/hashes ]] &&
                sha256sum --check --status "$bridge/hashes"; then
            export LD_LIBRARY_PATH="$bridge${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
        fi
        SAL_USE_VCLPLUGIN=gtk3 libreoffice "-env:UserInstallation=$uri" --nologo "$arg" ;;
    video) totem "$arg" ;;
    *) exit 2 ;;
esac
