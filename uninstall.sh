#!/bin/bash
set -eu
dest=$HOME/.local/lib/tty-gui
bin=$HOME/.local/bin
[[ -f $dest/.installed && ! -L $dest ]] || { echo 'No tty-gui installation found.'; exit 0; }
for cmd in tty-open tty-gui web edge pdf image office video text hwp; do
    target=$(readlink "$bin/$cmd" || :)
    if [[ $target == "$dest/bin/tty-open" || $target == "$dest/bin/tty-gui" ]]; then
        unlink "$bin/$cmd"
    fi
done
if [[ -f $dest/web.original ]]; then
    if [[ -e $bin/web || -L $bin/web ]]; then
        echo "Cannot restore web. Backup retained at $dest/web.original" >&2; exit 1
    fi
    mv "$dest/web.original" "$bin/web"
fi
for file in bin/{tty-open,tty-gui} libexec/{packages.sh,route.py,session.sh} \
    libexec/{packages,route,session} config/{openbox.xml,odf.xcu} .installed; do
    if [[ -f $dest/$file ]]; then unlink "$dest/$file"; fi
done
rmdir "$dest"/{bin,config,libexec} "$dest"
echo 'Removed tty-gui. Profiles and logs were kept.'
