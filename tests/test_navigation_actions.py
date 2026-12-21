"""Exercise window actions when the compiled resources and a display are available."""

import gc
import weakref
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import patch
from zipfile import ZipFile

import gi
import pytest

from pynocchio.reader import Reader

if TYPE_CHECKING:
    from pynocchio.application import PynocchioApplication
    from pynocchio.window import PynocchioMainWindow


@pytest.fixture(scope="module")
def app() -> "PynocchioApplication":
    if not Path("build/pynocchio.gresource").exists():
        pytest.skip("Requires built application resources")

    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, Gio

    Gio.resources_register(Gio.Resource.load("build/pynocchio.gresource"))

    from pynocchio.application import PynocchioApplication

    if Gdk.Display.get_default() is None:
        pytest.skip("Requires a GTK display")

    app = PynocchioApplication()
    app.set_flags(app.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
    app.register()
    return app


@pytest.fixture
def window(app: "PynocchioApplication") -> Iterator["PynocchioMainWindow"]:
    from pynocchio.window import PynocchioMainWindow

    app.activate()

    window = app.get_active_window()
    assert isinstance(window, PynocchioMainWindow)

    try:
        yield window
    finally:
        for remaining in app.get_windows():
            remaining.close()


@pytest.fixture
def book(tmp_path: Path) -> Path:
    from gi.repository import GdkPixbuf

    pixel = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 1, 1)
    assert pixel is not None
    pixel.fill(0)
    _, png = pixel.save_to_bufferv("png", [], [])

    comic = tmp_path / "book.cbz"
    with ZipFile(comic, "w") as archive:
        archive.writestr("1.png", png)
        archive.writestr("2.png", b"broken")
        archive.writestr("3.png", png)

    return comic


def test_navigation_actions_preserve_state_on_load_failure(
    window: "PynocchioMainWindow", book: Path
) -> None:
    from gi.repository import Gio, GLib

    actions = window.navigation_actions
    assert not any(action.get_enabled() for action in actions.values())

    window.open_file(Gio.File.new_for_path(str(book)))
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


def test_external_open_and_window_actions(
    app: "PynocchioApplication", window: "PynocchioMainWindow", book: Path
) -> None:
    from gi.repository import Gio, GLib

    from pynocchio.window import PynocchioMainWindow

    app.activate()
    assert app.get_windows() == [window]

    for action, key in (
        ("app.new-window", "n"),
        ("win.open", "o"),
        ("win.close", "w"),
        ("app.quit", "q"),
    ):
        assert app.get_accels_for_action(action) == [f"<Control>{key}"]

    section = window.primary_menu.get_item_link(0, Gio.MENU_LINK_SECTION)
    assert section is not None
    new_window = section.get_item_attribute_value(0, Gio.MENU_ATTRIBUTE_ACTION, None)
    assert new_window is not None
    assert new_window.get_string() == "app.new-window"

    file = Gio.File.new_for_path(str(book))
    app.open([file, file], "")
    assert len(app.get_windows()) == 2

    other = next(item for item in app.get_windows() if item != window)
    assert isinstance(other, PynocchioMainWindow)
    assert other.comic is not None and window.comic is not None
    assert other.comic is not window.comic
    assert other.picture.get_paintable() != window.picture.get_paintable()

    window.activate_action("win.last", None)
    window.activate_action("win.fit", GLib.Variant("s", "width"))
    assert window.reader == Reader(3, 2)
    assert other.reader == Reader(3)
    assert other.get_action_state("fit") == GLib.Variant("s", "window")
    assert other.get_action_enabled("next")

    invalid = Gio.File.new_for_path(str(book.with_suffix(".missing")))
    window.open_file(invalid)
    assert window.reader == Reader(3, 2)

    assert window.activate_action(new_window.get_string(), None)
    assert len(app.get_windows()) == 3
    app.open([invalid, file], "")
    assert len(app.get_windows()) == 4
    assert window.reader == Reader(3, 2)

    window.activate_action("win.close", None)
    assert window not in app.get_windows()
    assert window.comic is None
    assert window.picture.get_paintable() is None
    other.activate_action("win.last", None)
    assert other.reader == Reader(3, 2)


def test_encrypted_member_recovery(window: "PynocchioMainWindow", book: Path) -> None:
    from gi.repository import Gio

    with ZipFile(book) as source:
        png = source.read("1.png")

    def flagged_book(name: str) -> Gio.File:
        path = book.with_name(f"{name}.cbz")

        with ZipFile(path, "w") as archive:
            archive.writestr(name, png)
            archive.writestr("1.png", png)
            archive.writestr("3.png", png)

        data = bytearray(path.read_bytes())
        # Mark the first physical member encrypted in both headers.
        data[6] |= 1
        data[data.index(b"PK\x01\x02") + 8] |= 1
        path.write_bytes(data)

        return Gio.File.new_for_path(str(path))

    window.open_file(flagged_book("2.png"))
    comic = window.comic
    assert comic is not None

    window.navigation_actions["last"].activate(None)
    assert window.reader == Reader(3, 2)
    picture = window.picture.get_paintable()

    candidate = flagged_book("0.png")
    with patch.object(ZipFile, "close", autospec=True, side_effect=ZipFile.close) as close:
        window.open_file(candidate)
        close.assert_called_once()

    assert window.comic is comic
    assert window.reader == Reader(3, 2)
    assert window.picture.get_paintable() == picture

    window.navigation_actions["previous"].activate(None)
    assert window.reader == Reader(3, 2)
    assert window.picture.get_paintable() == picture

    window.navigation_actions["first"].activate(None)
    assert window.reader == Reader(3)


def test_closed_window_is_released(
    app: "PynocchioApplication", window: "PynocchioMainWindow", book: Path
) -> None:
    from gi.repository import Gio, GLib

    from pynocchio.window import PynocchioMainWindow

    app.activate_action("new-window", None)
    other = next(item for item in app.get_windows() if item != window)
    assert isinstance(other, PynocchioMainWindow)
    assert other.get_mapped()

    other.open_file(Gio.File.new_for_path(str(book)))
    assert other.comic is not None

    wrapper = weakref.ref(other)
    native = other.weak_ref()
    picture = other.picture.weak_ref()

    assert other.activate_action("win.close", None)
    del other

    context = GLib.MainContext.default()
    while context.iteration(False):
        pass

    gc.collect()
    assert wrapper() is None
    assert native() is None
    assert picture() is None
    assert app.get_windows() == [window]
    assert window.get_mapped()
