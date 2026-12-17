#!/bin/bash
# Run with xvfb-run -a dbus-run-session -- bash tests/cli.sh PATH_TO_YAKLOCK
set -euo pipefail
clock=$1
export GDK_BACKEND=x11 NO_AT_BRIDGE=1 GSETTINGS_BACKEND=memory GIO_USE_VFS=local
/usr/bin/python3 tests/face.py "$clock"
/usr/bin/python3 tests/preferences.py "$clock"
TEST_LAYER_VERSION=3 /usr/bin/python3 tests/preferences.py "$clock"
timeout 180 /usr/bin/python3 tests/profiles.py "$clock"
export XDG_CONFIG_HOME
XDG_CONFIG_HOME=$(mktemp -d)
mkdir "$XDG_CONFIG_HOME/yaklock"
config="$XDG_CONFIG_HOME/yaklock/options.json"
version=$(sed -n '1s/^yaklock (\([0-9.]*\)-.*/\1/p' debian/changelog)
"$clock" -version | grep -Fx "YaKlock $version"
env -u DISPLAY -u WAYLAND_DISPLAY "$clock" -diagnostics | grep -F 'Configuration status: missing'
test ! -e "$config"
trap 'kill ${preview:-} ${primary:-} 2>/dev/null || true' EXIT

help=$(env -u DISPLAY -u WAYLAND_DISPLAY "$clock" -help)
for flag in -help -defaults -options -environment-defaults -diagnostics -version; do
    grep -Fq -- "$flag" <<<"$help"
done
if "$clock" -invalid; then exit 1; else test "$?" = 2; fi

wait_for_window() {
    timeout 15 xdotool search --all --sync --onlyvisible --pid "$1" --name "^$2$"
}

"$clock" &
primary=$!
wait_for_window "$primary" YaKlock
wait_for_window "$primary" 'YaKlock Preferences'
cp "$config" "$XDG_CONFIG_HOME/before"
timeout 10 "$clock" -options
wait_for_window "$primary" 'YaKlock Preferences'
"$clock" -defaults -options &
preview=$!
wait_for_window "$preview" 'YaKlock Preferences'
wait_for_window "$primary" 'YaKlock Preferences'
cmp "$config" "$XDG_CONFIG_HOME/before"
