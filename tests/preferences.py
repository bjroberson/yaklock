"""Exercise Apply against a packaged clock under Xvfb or a real Wayland session."""
import os
import runpy
import sys
import tempfile
import time
from unittest.mock import MagicMock

with tempfile.TemporaryDirectory() as config:
    os.environ["XDG_CONFIG_HOME"] = config
    module = runpy.run_path(sys.argv[1], run_name="yaklock_test")
    Gtk = module["Gtk"]
    ClockWindow = module["ClockWindow"]
    app = Gtk.Application(application_id="io.github.bjroberson.YaklockApplyTest")
    app.register()
    # Xvfb has no layer shell. Exercise the same GTK window replacement path.
    native = module["layer_shell"]() is not None
    if not native:
        ClockWindow.__init__.__globals__["layer_shell"] = lambda: MagicMock()
        print("Using simulated layer shell")
    else:
        print("Using native layer shell")

    def settle():
        for _ in range(20):
            while Gtk.events_pending():
                Gtk.main_iteration()
            time.sleep(0.01)

    window = ClockWindow(app)
    window.show_all()
    window.show_preferences()
    dialog = window.preferences
    unmapped = []
    dialog.connect("unmap", lambda *_: unmapped.append(True))

    def tabs():
        return dialog.get_content_area().get_children()[0]

    def apply():
        dialog.get_widget_for_response(Gtk.ResponseType.APPLY).clicked()
        settle()
        current, = app.get_windows()
        assert current.preferences is dialog and dialog.get_mapped() and not unmapped
        if current.widget_mode:
            shell = current.shell
            if native:
                assert shell.get_layer(current) == shell.Layer.BOTTOM
            else:
                shell.set_layer.assert_called_with(current, shell.Layer.BOTTOM)
        return current

    settle()
    assert apply() is window
    for mode, width in (("desktop", 370), ("desktop", 410), ("overlay", 450), ("window", 460)):
        tabs().get_nth_page(0).get_child_at(1, 0).set_active_id(mode)
        tabs().set_current_page(1)
        grid = tabs().get_nth_page(1)
        grid.get_child_at(1, 1).set_active_id("bottom-left")
        grid.get_child_at(1, 2).set_value(width)
        window = apply()
        assert window.active_mode == mode and window.widget_width == width
        if native and window.widget_mode:
            assert window.get_size().width == width
        assert window.position == "bottom-left" and tabs().get_current_page() == 1
        assert apply() is window
        assert not module["CONFIG_FILE"].exists()

    dialog.get_widget_for_response(Gtk.ResponseType.ACCEPT).clicked()
    assert module["load_options"]()["position"] == "bottom-left"
    assert dialog.get_mapped()
    tabs().get_nth_page(0).get_child_at(1, 0).set_active_id("overlay")
    dialog.response(Gtk.ResponseType.CLOSE)
    settle()
    window, = app.get_windows()
    assert window.active_mode == "overlay" and window.preferences is None
    assert module["load_options"]()["display_mode"] == "window"
    window.show_preferences()
    dialog = window.preferences
    unmapped.clear()
    dialog.connect("unmap", lambda *_: unmapped.append(True))
    assert apply() is window
    window.preferences.response(Gtk.ResponseType.CLOSE)
    settle()
    if native:
        assert window.shell.get_layer(window) == window.shell.Layer.TOP
    else:
        window.shell.set_layer.assert_called_with(window, window.shell.Layer.TOP)
        window.shell.try_force_commit.assert_called_with(window)
    window.destroy()
    assert module["load_options"]()["display_mode"] == "overlay"
