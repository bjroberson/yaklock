# YaKlock

YaKlock is a transparent, sticky digital clock for Omarchy, Ubuntu and Kubuntu desktops that keeps the time in sight and stays out of your way.

Resize it, keep it above your windows, adjust its opacity, or hide the decorations until only the digits remain. Right-click to customize it; YaKlock remembers your settings.

## Install on Omarchy or Arch Linux

For v0.13, download `yaklock-0.13-1-any.pkg.tar.zst` and `SHA256SUMS`
from [GitHub Releases](https://github.com/bjroberson/yaklock/releases/tag/v0.13)
into an empty directory. Close YaKlock before upgrading. From that directory run

```bash
sha256sum --check --ignore-missing SHA256SUMS && sudo pacman -U ./yaklock-0.13-1-any.pkg.tar.zst
```

The shared checksum file covers both distributions. Expect an OK result for
the package you downloaded.

### Build locally on Arch

Use a trusted checkout with Arch’s standard `base-devel` tools installed.
Review the [PKGBUILD](PKGBUILD), then run this as your regular user from
the repository root.

```bash
makepkg -si
```

This builds the local checkout, including any edits. The package requires
`python`, `python-gobject`, `python-cairo`, `gtk3` and `gtk-layer-shell`.
GTK4 Layer Shell cannot supply the GTK3 bindings. No compositor rules are
needed. The package installs the script, launcher and four icon sizes.

Open **YaKlock** in the application launcher or run `yaklock`. To check
the session before migrating settings, run `yaklock --diagnostics`.
On Hyprland, look for `GdkWaylandDisplay` and `Layer Shell: Available`.
Use `yaklock --defaults` for a separate preview without autosave.

For a local build upgrade, close YaKlock, update the checkout and run `makepkg -si`
again. Use `makepkg -fsi` to rebuild an existing package of the same
version. Remove the package with `sudo pacman -R yaklock`. Your user
settings remain in `${XDG_CONFIG_HOME:-$HOME/.config}/yaklock/`.

## Download for Ubuntu and Kubuntu

[Download the v0.13 Debian/Ubuntu package](https://github.com/bjroberson/yaklock/releases/tag/v0.13).
Under **Assets**, download the `.deb` and `SHA256SUMS` into an empty directory.
From that directory, verify and install the package.

```bash
sha256sum --check --ignore-missing SHA256SUMS && sudo apt install ./yaklock_0.13-1_all.deb
```

APT resolves the runtime dependencies automatically. After installation,
launch YaKlock from your application menu.

![YaKlock displaying bright green digits and the date over a desktop window](docs/screenshots/Example.png)


Track [known bugs](https://github.com/bjroberson/yaklock/issues?q=is%3Aissue+is%3Aopen+label%3Abug), [planned work](https://github.com/bjroberson/yaklock/issues), and [release milestones](https://github.com/bjroberson/yaklock/milestones).

## First launch and upgrading to v0.13

Preferences opens once for each desktop and session type, even with **Save
Options on Close** off. The first launch creates a profile such as
`hyprland-wayland`. A normal version upgrade keeps your choices and skips
onboarding.

Close older copies before upgrading. On the first normal launch with a
pre-v0.12 settings file, YaKlock asks you to choose:

- **Import Settings** keeps the existing clock appearance and assigns the
  previous window and widget choices to the current desktop.
- **Start Fresh** uses the defaults for your current environment.
- **Quit** leaves the file untouched and asks again next time.

Import and Start Fresh both back up the exact original file as
`options.json.<unique-id>.bak` in the configuration directory before writing
schema 2. If the file is damaged, you can start fresh or quit. YaKlock
refuses to overwrite an unsupported schema. To roll back, close all clocks,
keep a copy of the new file and restore the backup as `options.json` before
starting the older version.

## Command line

Run `yaklock` to open the clock with your saved settings.

| Command | Behavior |
| --- | --- |
| `yaklock -help` | Print usage and exit. Works without a display. |
| `yaklock -options` | Open Preferences on the running clock, starting it if needed. |
| `yaklock -defaults` | Preview environment defaults in a separate clock without autosave. |
| `yaklock -defaults -options` | Open Preferences on the preview. **Replace Saved Options** saves its shared appearance and current profile. |
| `yaklock -environment-defaults` | Alias for `-defaults`. |
| `yaklock -version` | Print the application version and exit. |
| `yaklock -diagnostics` | Report the detected environment and configuration status without changing settings. |

Double-dash forms also work, as does `-h` for help. From a checkout, use
`./yaklock` in place of `yaklock`.

## Install from source

If you prefer to install YaKlock from a source checkout, follow these steps.

### 1. Install dependencies

On Ubuntu or Kubuntu, install the packages YaKlock needs:

```bash
sudo apt update && sudo apt install -y git desktop-file-utils python3 python3-cairo python3-gi gir1.2-gtk-3.0
```

### 2. Get YaKlock

Download YaKlock into a new directory named `yaklock`:

```bash
git clone https://github.com/bjroberson/yaklock.git
```

### 3. Install YaKlock

Run this from the directory where you cloned YaKlock. It installs the clock, application-menu launcher, and icons for your user account:

```bash
(
set -e
cd yaklock
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$HOME/.local/bin" "$DATA_HOME/applications" "$DATA_HOME/icons"
install -m 755 yaklock "$HOME/.local/bin/yaklock"
desktop-file-install --dir="$DATA_HOME/applications" \
    --set-key=Exec --set-value="\"$HOME/.local/bin/yaklock\"" \
    io.github.bjroberson.yaklock.desktop
cp -R icons/. "$DATA_HOME/icons/"
)
```

### 4. Start YaKlock

Launch YaKlock from your application menu, or run:

```bash
"$HOME/.local/bin/yaklock" &
```

Right-click the clock to customize it. You can also pin YaKlock to your dock or panel from the application menu.

## Optional setup

### Start YaKlock at login

If you want YaKlock to start automatically when you sign in, run this after installing it:

```bash
(
set -e
AUTOSTART="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
mkdir -p "$AUTOSTART"
cp "${XDG_DATA_HOME:-$HOME/.local/share}/applications/io.github.bjroberson.yaklock.desktop" "$AUTOSTART/"
)
```

Launching YaKlock again activates the existing clock or opens its widget preferences.

To disable automatic startup:

```bash
rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/io.github.bjroberson.yaklock.desktop"
```

### Add a desktop shortcut

On KDE Plasma, you can add YaKlock to your desktop from the application menu. On GNOME, desktop shortcuts depend on your desktop-icons extension and may require allowing the launcher to run.

## Customize YaKlock

Open the **Clock** menu when window decorations are visible, or right-click
the clock face in any mode. Choose **Preferences…** to change the date format,
clock and date size, inactive opacity, transparency, window decorations, and
Always on Top in one window. **Font** applies an installed family to both the
time and date. **Digital (default)** uses matching segmented digits and
uppercase date lettering. Dates containing unsupported characters use a
sans-serif fallback. **Lock Time and Date Sizes** keeps their current size ratio
when you move either slider, stopping when either reaches its limit.
**Text color** applies to
both the time and date. **Reset to Default** brings back the original green.
Appearance changes preview immediately. Choose **Apply** to try a new display
mode or widget placement while keeping Preferences open on the same tab.
**Apply** does not write settings to disk. **Close** also applies pending changes.
Use **Save Options Now** to save them immediately, or leave **Save Options on
Close** enabled to save them when you close the clock.

![YaKlock Preferences window showing appearance, date, and window settings](docs/screenshots/Preferences.png)

The checkout includes its window icons. Settings are saved in
`${XDG_CONFIG_HOME:-$HOME/.config}/yaklock/options.json`.
Each window loads the saved options when it opens. Saving updates only the
options changed in that window. If two windows change the same option, the
last save wins.

### Environment profiles

Time and date sizes, size locking, font, text color, date format and autosave
are shared. Display mode, window decorations, transparency, inactive opacity,
Always on Top, monitor, position, insets and dimensions belong to the active
profile. A new profile starts with the shared appearance.

**Preferences → Environment** shows the app and schema versions, desktop,
session, GTK backend, Layer Shell availability, active profile, monitor count
and configuration path. **Copy Diagnostics** includes the path, which may
contain your username.

- **Restore Environment Defaults** resets only this profile.
- **Restore Factory Defaults** also resets the shared appearance and uses
  the original Window mode. Both preserve the autosave preference and other
  profiles. Normal save rules apply.

## Desktop environment

YaKlock has been tested on Ubuntu 26.04 LTS with GNOME and KDE Plasma in Wayland sessions.
On Hyprland, YaKlock prefers native Wayland. Other desktops continue to
prefer XWayland when available for the Always on Top request. An explicit
`GDK_BACKEND` takes precedence.

### Hyprland widgets

For a source checkout on Ubuntu, install `gir1.2-gtklayershell-0.1` and run
`./yaklock`. In **Preferences → Display mode**, choose a mode and click
**Apply**.

New Hyprland profiles default to **Overlay** when native GTK Layer Shell is
available. Otherwise the default is **Window**. Transparent backgrounds are
enabled by default when the screen supports composited RGBA windows.
Imported preferences take priority.

- **Window** uses a normal window. Hyprland can tile it.
- **Desktop** sits above the wallpaper and behind normal windows.
- **Overlay** sits above normal windows. Fullscreen apps may cover it.

Under **Preferences → Widget placement**, choose a monitor and one of nine
positions. Set width and height in logical pixels. Insets measure inward
from the selected edges. Centering an axis disables its inset. Click
**Apply** to update the placement. Desktop and Overlay share the placement.
On compositors with Layer Shell version 4 or later, Preferences opens above
Overlay and moves to the right when the clock is anchored on the left.
**Apply** keeps Preferences open so you can check the clock’s placement.
On older versions, Overlay moves behind normal windows until you close
Preferences.

**Reset placement** restores Automatic, top right, 460 × 136 and 24 px insets.

On Hyprland, YaKlock reads monitor names and panel reservations from
`hyprctl -j monitors` when available. Otherwise it identifies displays by
their coordinates. Automatic lets the compositor choose the output and
limits the size and insets to fit the smallest available dimensions.
A missing monitor uses Automatic without overwriting your selection.
Reopen YaKlock after changing the monitor layout to reapply placement.

Widgets stay on their output across workspace changes, reserve no screen
space and take no keyboard focus. Window decorations, inactive opacity, dragging
and Always on Top apply only in Window mode. For a transparent clock,
enable **Transparent Background**.

Right-click the clock for Preferences or Close. Launching YaKlock again
also opens Preferences in widget mode, useful when the clock is covered.
Use **Save Options Now** if saving on close is disabled.

Without a compatible Wayland session and GTK Layer Shell bindings,
YaKlock opens a regular window and retains the saved widget preference.

## Building and releasing

See the [v0.13 release notes](docs/v0.13.md). For a new version, update
`VERSION`, `debian/changelog`, `PKGBUILD`, the notes and download examples.
Refresh the upgrade baseline in the [package workflow](.github/workflows/debian-package.yml).

Both jobs build the same commit and test installation, upgrade and GTK behavior.
PRs and manual runs only validate. Merging the corresponding `release/vX.Y`
PR into `main` authorizes publication after both jobs pass. The workflow
checks the tag and downloads the staged packages to verify their shared
checksum file before making the draft public. Existing releases stay intact.
If staging fails, inspect the draft and tag before retrying.

## License

Copyright © 2026 Brian Roberson.

YaKlock, including its launcher and bundled icons, is licensed under the GNU
General Public License, version 3 or any later version
(`GPL-3.0-or-later`). See [LICENSE](LICENSE).

## AI-assisted development

YaKlock is a personal project developed with help from OpenAI's
ChatGPT and Codex for design, coding, debugging, and testing.
The human maintainer sets the direction, reviews changes, performs
manual testing, and makes the final merge and release decisions.

Bugs are still bugs, regardless of who—or what—wrote them.
Please report them in [GitHub Issues](https://github.com/bjroberson/yaklock/issues).
