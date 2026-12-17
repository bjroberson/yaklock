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
        simulated = MagicMock()
        simulated.get_protocol_version.return_value = int(os.getenv("TEST_LAYER_VERSION", "4"))
        ClockWindow.__init__.__globals__["layer_shell"] = lambda: simulated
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

    def layer_of(widget):
        if native:
            return module["layer_shell"]().get_layer(widget)
        return next(call.args[1] for call in reversed(simulated.set_layer.call_args_list)
                    if call.args[0] is widget)

    def apply():
        dialog.get_widget_for_response(Gtk.ResponseType.APPLY).clicked()
        settle()
        current, = app.get_windows()
        assert current.preferences is dialog and dialog.get_mapped() and not unmapped
        shell = current.shell
        if shell.get_protocol_version() >= 4:
            if native:
                assert shell.get_layer(dialog) == shell.Layer.OVERLAY
                right = current.active_mode == "overlay" and current.position.endswith("-left")
                assert shell.get_anchor(dialog, shell.Edge.RIGHT) == right
                assert shell.get_anchor(dialog, shell.Edge.LEFT) != right
                assert shell.get_keyboard_mode(dialog) == shell.KeyboardMode.ON_DEMAND
            else:
                shell.set_layer.assert_any_call(dialog, shell.Layer.OVERLAY)
        if current.widget_mode:
            top = current.active_mode == "overlay" and dialog.dialog_shell
            assert layer_of(current) == (shell.Layer.TOP if top else shell.Layer.BOTTOM)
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
    assert layer_of(window) == window.shell.Layer.TOP
    window.destroy()
    assert module["load_options"]()["display_mode"] == "overlay"
