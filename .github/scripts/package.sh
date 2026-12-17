#!/usr/bin/env bash
# Only run on disposable CI systems. Install the candidate twice, once as an upgrade.
set -euo pipefail
desktop=io.github.bjroberson.yaklock.desktop
baseline=64f94d40741ed38c4dbb3e22e5719b5de9a62102
work=$(mktemp -d)
BASELINE=$work/previous
artifacts=$PWD/artifacts
mkdir "$artifacts"
if [[ $1 == arch ]]; then
    # Drop root for Git, even when the mounted runner UID has no passwd entry.
    owner=$(stat -c %u .)
    group=$(stat -c %g .)
    as_owner=(setpriv --reuid "$owner" --regid "$group" --clear-groups)
    head=$("${as_owner[@]}" git rev-parse HEAD)
    [[ $head == "$GITHUB_SHA" ]]
    useradd -m -U builder
    chown builder:builder "$work"
    export_source() {
        runuser -u builder -- mkdir "$2"
        "${as_owner[@]}" git archive "$1" | runuser -u builder -- tar -x -C "$2"
    }
    export_source "$baseline" "$BASELINE"
    export_source "$head" "$work/current"
    stat -c '%n %u:%g %a' . .git "$BASELINE" "$work/current"
    (cd "$BASELINE" && runuser -u builder -- makepkg --noconfirm)
    cd "$work/current"
    runuser -u builder -- makepkg --noconfirm
    package="$artifacts/yaklock-$VERSION-1-any.pkg.tar.zst"
    mv "yaklock-$VERSION-1-any.pkg.tar.zst" "$package"
    [[ $(pacman -Qp "$package") == "yaklock $VERSION-1" ]]
    install=(pacman -U --noconfirm)
    remove=(pacman -R --noconfirm yaklock)
    previous="$BASELINE/yaklock-0.12-2-any.pkg.tar.zst"
else
    [[ $(git rev-parse HEAD) == "$GITHUB_SHA" ]]
    mkdir "$BASELINE"
    git archive "$baseline" | tar -x -C "$BASELINE"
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
