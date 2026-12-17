#!/usr/bin/env bash
# Only run on disposable CI systems. Install the candidate twice, once as an upgrade.
set -euo pipefail
desktop=io.github.bjroberson.yaklock.desktop
mkdir artifacts
if [[ $1 == arch ]]; then
    useradd -m -U builder
    chown -R builder:builder "$PWD" "$BASELINE"
    # GitHub mounts the workspace below a container-specific path.
    runuser -u builder -- bash -c 'cd "$1" && makepkg --noconfirm' _ "$BASELINE"
    runuser -u builder -- makepkg --noconfirm
    package="artifacts/yaklock-$VERSION-1-any.pkg.tar.zst"
    mv "yaklock-$VERSION-1-any.pkg.tar.zst" "$package"
    [[ $(pacman -Qp "$package") == "yaklock $VERSION-1" ]]
    install=(pacman -U --noconfirm)
    remove=(pacman -R --noconfirm yaklock)
    previous="$BASELINE/yaklock-0.12-2-any.pkg.tar.zst"
else
    [[ $(dpkg-parsechangelog -SVersion) == "$VERSION-1" ]]
    (cd "$BASELINE" && dpkg-buildpackage -us -uc -b)
    dpkg-buildpackage -us -uc -b
    package="artifacts/yaklock_${VERSION}-1_all.deb"
    mv "../yaklock_${VERSION}-1_all.deb" "$package"
    [[ $(dpkg-deb -f "$package" Version) == "$VERSION-1" ]]
    install=(sudo dpkg -i)
    remove=(sudo dpkg -r yaklock)
    previous="$BASELINE/../yaklock_0.12-1_all.deb"
fi

"${install[@]}" "$previous"
yaklock -version | grep -Fx 'YaKlock 0.12'
"${install[@]}" "$package"
yaklock -version | grep -Fx "YaKlock $VERSION"
"${remove[@]}"
test ! -e /usr/bin/yaklock
"${install[@]}" "$package"
test -x /usr/bin/yaklock
cmp yaklock /usr/bin/yaklock
cmp "$desktop" "/usr/share/applications/$desktop"
desktop-file-validate "/usr/share/applications/$desktop"
for icon in icons/hicolor/*/apps/yaklock.png; do
    cmp "$icon" "/usr/share/$icon"
done

if [[ $1 == arch ]]; then
    runuser -u builder -- bash -ec '
        export DISPLAY=:99 XDG_RUNTIME_DIR=$(mktemp -d)
        Xvfb :99 -screen 0 1280x800x24 -nolisten tcp &
        server=$!
        trap "kill $server" EXIT
        for i in {1..50}; do
            [[ -S /tmp/.X11-unix/X99 ]] && break
            sleep 0.1
        done
        dbus-run-session -- bash tests/cli.sh /usr/bin/yaklock'
else
    xvfb-run -a dbus-run-session -- bash tests/cli.sh /usr/bin/yaklock
fi
