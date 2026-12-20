"""Exercise window actions when the compiled resources and a display are available."""

from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import ZipFile

import gi
import pytest

from pynocchio.reader import Reader

if TYPE_CHECKING:
    from pynocchio.window import PynocchioMainWindow


@pytest.fixture(scope="module")
def window() -> Iterator["PynocchioMainWindow"]:
    if not Path("build/pynocchio.gresource").exists():
        pytest.skip("Requires built application resources")

    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, Gio

    Gio.resources_register(Gio.Resource.load("build/pynocchio.gresource"))

    from pynocchio.application import PynocchioApplication
    from pynocchio.window import PynocchioMainWindow

    if Gdk.Display.get_default() is None:
        pytest.skip("Requires a GTK display")

    app = PynocchioApplication()
    app.set_flags(Gio.ApplicationFlags.NON_UNIQUE)
    app.register()
    app.activate()

    window = app.get_active_window()
    assert isinstance(window, PynocchioMainWindow)

    try:
        yield window
    finally:
        window.close()


def test_navigation_actions_preserve_state_on_load_failure(
    window: "PynocchioMainWindow", tmp_path: Path
) -> None:
    from gi.repository import GdkPixbuf, GLib

    actions = window.navigation_actions
    assert not any(action.get_enabled() for action in actions.values())

    pixel = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 1, 1)
    assert pixel is not None
    pixel.fill(0)
    _, png = pixel.save_to_bufferv("png", [], [])

    comic = tmp_path / "book.cbz"
    with ZipFile(comic, "w") as archive:
        archive.writestr("1.png", png)
        archive.writestr("2.png", b"broken")
        archive.writestr("3.png", png)

    window._open(comic)
    assert window.reader == Reader(3)
    assert not actions["previous"].get_enabled()
    assert actions["go-to"].get_enabled()

    picture = window.picture.get_paintable()
    viewport = window.viewport
    fit = window.lookup_action("fit")
    assert fit is not None
    assert fit.get_state() == GLib.Variant("s", "window")

    viewport.allocate(600, 400, -1, None)
    assert window.picture.get_height() == 400

    fit.activate(GLib.Variant("s", "height"))
    viewport.allocate(300, 400, -1, None)
    assert window.picture.get_width() == 400

    fit.activate(GLib.Variant("s", "width"))
    viewport.allocate(600, 400, -1, None)
    assert window.picture.get_height() == 600

    viewport.allocate(800, 400, -1, None)
    assert window.picture.get_height() == 800
    assert window.picture.get_paintable() == picture

    scroll = viewport.get_vadjustment()
    scroll.set_value(100)
    actions["next"].activate(None)
    assert scroll.get_value() == 100
    assert window.reader == Reader(3)
    assert window.picture.get_paintable() == picture
    assert actions["next"].get_enabled()

    actions["last"].activate(None)
    assert scroll.get_value() == 0
    assert fit.get_state() == GLib.Variant("s", "width")
    assert window.reader == Reader(3, 2)
    assert not actions["next"].get_enabled()

    actions["first"].activate(None)
    assert window.reader == Reader(3)


def test_fullscreen_header(window: "PynocchioMainWindow", monkeypatch: pytest.MonkeyPatch) -> None:
    from gi.repository import Gtk

    toolbar = window.toolbar_view
    motion = next(
        controller
        for controller in toolbar.observe_controllers()
        if isinstance(controller, Gtk.EventControllerMotion)
    )
    application = window.get_application()
    assert application is not None
    assert application.get_accels_for_action("win.fullscreen") == ["F11"]

    monkeypatch.setattr(window, "is_fullscreen", lambda: True)
    window.notify("fullscreened")
    assert toolbar.get_extend_content_to_top_edge()
    assert not toolbar.get_reveal_top_bars()

    motion.emit("motion", 100, 1)
    assert toolbar.get_reveal_top_bars()

    window.menu_button.popup()
    motion.emit("leave")
    assert toolbar.get_reveal_top_bars()
    assert not window._exit_fullscreen(window, None)

    window.menu_button.popdown()
    assert not toolbar.get_reveal_top_bars()

    monkeypatch.setattr(window, "is_fullscreen", lambda: False)
    window.notify("fullscreened")
    assert not toolbar.get_extend_content_to_top_edge()
    assert toolbar.get_reveal_top_bars()
