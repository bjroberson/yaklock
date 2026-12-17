# Build from the root of a YaKlock checkout.
pkgname=yaklock
pkgver=0.13
pkgrel=1
pkgdesc='Customizable digital clock with desktop and overlay widgets for Wayland'
arch=('any')
url='https://github.com/bjroberson/yaklock'
license=('GPL-3.0-or-later')
depends=('python' 'python-cairo' 'python-gobject' 'gtk3' 'gtk-layer-shell')

package() {
    cd "$startdir"
    install -Dm755 yaklock "$pkgdir/usr/bin/yaklock"
    install -Dm644 io.github.bjroberson.yaklock.desktop -t "$pkgdir/usr/share/applications"
    local icon
    for icon in icons/hicolor/*/apps/yaklock.png; do
        install -Dm644 "$icon" "$pkgdir/usr/share/$icon"
    done
}
