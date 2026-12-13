"""Exercise onboarding, profile switches and assisted migration in disposable storage."""
import json
import os
import runpy
import sys
import tempfile
from unittest.mock import patch


def check(module):
    g = module["activate"].__globals__
    Gtk, GLib = g["Gtk"], g["GLib"]
    file = g["CONFIG_FILE"]
    app = Gtk.Application(application_id="io.github.bjroberson.YaklockProfileTest")
    app.register()
    app.defaults_preview = False

    def launch():
        g["activate"](app)
        window, = app.get_windows()
        return window

    def answer(response):
        def respond():
            prompt, = [w for w in Gtk.Window.list_toplevels()
                       if isinstance(w, Gtk.MessageDialog) and w.get_visible()]
            prompt.response(response)
            return False
        GLib.idle_add(respond)

    def read():
        return json.loads(file.read_text())

    def backups():
        return list(file.parent.glob("options.json.*.bak"))

    with patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": "ubuntu:GNOME"}, clear=True):
        assert g["desktop_name"]() == "gnome"
    with patch.dict(os.environ, {"XDG_SESSION_DESKTOP": "plasma"}, clear=True):
        assert g["desktop_name"]() == "kde"
    with patch.dict(g, DESKTOP="hyprland", layer_shell=lambda: None):
        assert g["environment_defaults"]()["display_mode"] == "window"
    with patch.dict(g, DESKTOP="hyprland", layer_shell=lambda: True):
        assert g["environment_defaults"]()["display_mode"] == "overlay"

    app.defaults_preview = True
    window = launch()
    assert window.preferences is None
    window.destroy()
    assert not file.exists()
    app.defaults_preview = False

    window = launch()
    assert window.preferences and read()["config_version"] == g["CONFIG_VERSION"]
    tabs = window.preferences.get_content_area().get_children()[0]
    assert tabs.get_tab_label_text(tabs.get_nth_page(2)) == "Environment"
    window.destroy()
    g["write_options"]({"clock_size": 71, "save_on_close": False, "widget_width": 420})
    with patch.dict(g, PROFILE="other-x11", DESKTOP="other"):
        window = launch()
        assert window.preferences and window.clock_size == 71 and not window.save_on_close
        assert window.widget_width == 460 and window.active_mode == "window"
        window.destroy()
        window = launch()
        assert window.preferences is None
        window.destroy()
        g["write_options"]({"widget_width": 550, "clock_size": 80})
    with patch.dict(g, VERSION="999.0"):
        window = launch()
        assert window.preferences is None and window.widget_width == 420
        assert window.clock_size == 80 and read()["app_version"] == "999.0"
        window.destroy()
    assert read()["profiles"]["other-x11"]["widget_width"] == 550

    legacy = b'{"clock_size": 45, "display_mode": "window", "save_on_close": false}'
    file.write_bytes(legacy)
    answer(Gtk.ResponseType.CANCEL)
    g["activate"](app)
    assert not app.get_windows() and file.read_bytes() == legacy and not backups()
    answer(Gtk.ResponseType.ACCEPT)
    window = launch()
    assert window.preferences and window.clock_size == 45 and window.active_mode == "window"
    assert not window.save_on_close and backups()[0].read_bytes() == legacy
    tabs = window.preferences.get_content_area().get_children()[0]
    tabs.set_current_page(2)
    for factory in (False, True):
        label = "Restore Factory Defaults" if factory else "Restore Environment Defaults"
        button, = [b for b in tabs.get_nth_page(2).get_children()
                   if isinstance(b, Gtk.Button) and b.get_label() == label]
        answer(Gtk.ResponseType.ACCEPT)
        button.clicked()
        window, = app.get_windows()
        tabs = window.preferences.get_content_area().get_children()[0]
        assert tabs.get_current_page() == 2
        assert window.clock_size == (100 if factory else 45)
        assert not window.save_on_close
    window.destroy()
    assert g["load_options"]()["clock_size"] == 45
    assert not g["initialize_profile"]()

    file.write_bytes(b'broken')
    answer(Gtk.ResponseType.REJECT)
    assert g["initialize_profile"]()
    assert b'broken' in [p.read_bytes() for p in backups()]
    assert g["load_options"]() == g["environment_defaults"]()
    future = b'{"config_version": 999}'
    file.write_bytes(future)
    for attempt in (g["initialize_profile"], lambda: g["write_options"]({}),
                    lambda: g["write_options"]({}, original=legacy, migrate=True)):
        try:
            attempt()
        except OSError:
            pass
        else:
            raise AssertionError("Unsafe configuration write allowed")
        assert file.read_bytes() == future
    print("Onboarding, profiles, migration, backup and recovery passed")


with tempfile.TemporaryDirectory() as config:
    os.environ["XDG_CONFIG_HOME"] = config
    check(runpy.run_path(sys.argv[1], run_name="yaklock_profile_test"))
