#!/bin/bash
set -euo pipefail
umask 077
if (( $# > 1 )) || [[ $# == 1 && $1 != --replace-web ]]; then
    echo 'Usage: ./install.sh [--replace-web]' >&2
    exit 2
fi
cd "$(dirname "$0")"
dest=$HOME/.local/lib/tty-gui
bin=$HOME/.local/bin
commands=(tty-open web pdf image office video text)
if [[ $(dpkg --print-architecture) == riscv64 ]]; then
    if command -v Alhangeul >/dev/null; then commands+=(hwp); fi
    if command -v microsoft-edge-stable >/dev/null; then commands+=(edge); fi
else
    commands+=(edge hwp)
fi
if [[ -e $dest && ! -f $dest/.installed || -L $dest ]]; then
    echo "Unmanaged install directory: $dest" >&2; exit 1
fi
for cmd in "${commands[@]}"; do
    path=$bin/$cmd
    if [[ -e $path || -L $path ]]; then
        target=$(readlink "$path" || :)
        if [[ $target == "$dest/bin/tty-open" || $target == "$dest/bin/tty-gui" ]]; then continue; fi
        if [[ $cmd == web && ${1-} == --replace-web && -f $path && ! -L $path && ! -e $dest/web.original ]]; then
            continue
        fi
        echo "Refusing to overwrite $path" >&2; exit 1
    fi
done
./dependencies.sh
bin/tty-open --check
mkdir -p "$bin" "$dest"/{bin,libexec,config}
touch "$dest/.installed"
for f in libexec/packages.sh libexec/route.py libexec/session.sh config/openbox.xml config/odf.xcu bin/tty-open; do
    mode=700
    if [[ $f == config/* ]]; then mode=600; fi
    install -m "$mode" "$f" "$dest/$f.new"
    mv -T "$dest/$f.new" "$dest/$f"
done
if [[ -f $bin/web && ! -L $bin/web ]]; then
    mv "$bin/web" "$dest/web.original"
    echo "Previous web saved at $dest/web.original"
fi
for cmd in "${commands[@]}"; do
    ln -sfnT "$dest/bin/tty-open" "$bin/$cmd"
done
# Retire only the previous launcher managed by this installer.
if [[ $(readlink "$bin/tty-gui" || :) == "$dest/bin/tty-gui" ]]; then
    unlink "$bin/tty-gui"
fi
for old in bin/tty-gui libexec/packages libexec/route libexec/session; do
    if [[ -f $dest/$old ]]; then unlink "$dest/$old"; fi
done
echo "Installed in $bin. Run tty-open --help."
