"""Exercise window actions when the compiled resources and a display are available."""

import gc
import weakref
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import Mock, patch
from zipfile import ZipFile

import gi
import pytest

from gibi.reader import Reader

if TYPE_CHECKING:
    from gibi.application import GibiApplication
    from gibi.window import GibiMainWindow


@pytest.fixture(scope="module")
def app() -> "GibiApplication":
    if not Path("build/gibi.gresource").exists():
        pytest.skip("Requires built application resources")

    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, Gio

    Gio.resources_register(Gio.Resource.load("build/gibi.gresource"))

    from gibi.application import GibiApplication

    if Gdk.Display.get_default() is None:
        pytest.skip("Requires a GTK display")

    app = GibiApplication()
    app.set_flags(app.get_flags() | Gio.ApplicationFlags.NON_UNIQUE)
    app.register()
    return app


@pytest.fixture
def window(app: "GibiApplication") -> Iterator["GibiMainWindow"]:
    from gibi.window import GibiMainWindow

    app.activate()

    window = app.get_active_window()
    assert isinstance(window, GibiMainWindow)

    try:
        yield window
    finally:
        for remaining in app.get_windows():
            remaining.close()


def _png(width: int, height: int) -> bytes:
    from gi.repository import GdkPixbuf

    pixel = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, width, height)
    assert pixel is not None
    pixel.fill(0)
    _, png = pixel.save_to_bufferv("png", [], [])

    return png


@pytest.fixture
def book(tmp_path: Path) -> Path:
    png = _png(2, 3)
    comic = tmp_path / "book.cbz"
    with ZipFile(comic, "w") as archive:
        archive.writestr("1.png", png)
        archive.writestr("2.png", b"broken")
        archive.writestr("3.png", png)

    return comic


def test_application_identity_and_about(app: "GibiApplication", window: "GibiMainWindow") -> None:
    from gi.repository import Adw

    assert app.get_application_id() == "io.github.mstuttgart.Gibi"
    assert window.__gtype__.name == "GibiMainWindow"
    assert window.picture.__gtype__.name == "GibiPagePicture"

    app.activate_action("about", None)
    dialog = window.get_visible_dialog()

    assert isinstance(dialog, Adw.AboutDialog)
    assert dialog.get_application_name() == "Gibi"
    dialog.close()


def test_navigation_actions_preserve_state_on_load_failure(
    window: "GibiMainWindow", book: Path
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
    window.activate_action("win.fit", GLib.Variant("s", "width"))
    viewport.allocate(600, 400, -1, None)

    scroll = viewport.get_vadjustment()
    scroll.set_value(100)
    actions["next"].activate(None)
    assert scroll.get_value() == 100
    assert window.reader == Reader(3)
    assert window.picture.get_paintable() == picture
    assert actions["next"].get_enabled()

    actions["last"].activate(None)
    assert scroll.get_value() == 0
    assert window.get_action_state("fit") == GLib.Variant("s", "width")
    assert window.reader == Reader(3, 2)
    assert not actions["next"].get_enabled()

    actions["first"].activate(None)
    assert window.reader == Reader(3)


def test_rectangular_page_fitting(window: "GibiMainWindow", book: Path) -> None:
    from gi.repository import Gio, GLib, Gtk

    window.open_file(Gio.File.new_for_path(str(book)))
    picture = window.picture
    texture = picture.get_paintable()
    assert texture is not None

    viewport = window.viewport
    assert window.get_action_state("fit") == GLib.Variant("s", "window")
    viewport.allocate(600, 400, -1, None)
    assert picture.get_content_fit() == Gtk.ContentFit.CONTAIN
    assert (picture.get_width(), picture.get_height()) == (600, 400)

    window.activate_action("win.fit", GLib.Variant("s", "height"))
    viewport.allocate(150, 300, -1, None)
    assert (picture.get_width(), picture.get_height()) == (200, 300)

    window.activate_action("win.fit", GLib.Variant("s", "width"))
    viewport.allocate(400, 300, -1, None)
    assert (picture.get_width(), picture.get_height()) == (400, 600)

    viewport.allocate(600, 300, -1, None)
    assert (picture.get_width(), picture.get_height()) == (600, 900)
    assert picture.get_paintable() == texture


def test_same_window_replacement(window: "GibiMainWindow", tmp_path: Path) -> None:
    from gi.repository import Gio

    original = tmp_path / "original.cbz"
    replacement = tmp_path / "replacement.cbz"
    png = _png(2, 3)

    with ZipFile(original, "w") as archive:
        archive.writestr("1.png", png)
        archive.writestr("2.png", png)

    with ZipFile(replacement, "w") as archive:
        archive.writestr("1.png", _png(3, 2))
        archive.writestr("2.png", _png(4, 2))

    window.open_file(Gio.File.new_for_path(str(original)))
    first = window.comic
    assert first is not None
    window.activate_action("win.last", None)
    assert window.reader == Reader(2, 1)
    assert window.comic_title.get_text() == original.stem
    picture = window.picture.get_paintable()

    window.open_file(Gio.File.new_for_path(str(replacement)))
    second = window.comic
    assert second is not None and second is not first
    assert window.comic_title.get_text() == replacement.stem
    assert window.reader == Reader(2)
    page = window.picture.get_paintable()
    assert page != picture
    assert page.get_intrinsic_width() == 3

    with pytest.raises(ValueError):
        first.read_page(0)

    window.activate_action("win.next", None)
    assert window.reader == Reader(2, 1)
    assert window.picture.get_paintable().get_intrinsic_width() == 4

    assert window.activate_action("win.close", None)

    with pytest.raises(ValueError):
        second.read_page(0)


def _activate_shortcut(window: "GibiMainWindow", key: str) -> bool:
    """Invoke the window shortcut directly, without synthesizing a key event."""
    from gi.repository import Gtk

    action = next(
        shortcut.get_action()
        for controller in window.observe_controllers()
        if isinstance(controller, Gtk.ShortcutController)
        for shortcut in controller
        if shortcut.get_trigger().to_string() == key
    )
    return bool(action.activate(Gtk.ShortcutActionFlags.EXCLUSIVE, window, None))


def test_space_defers_to_buttons(window: "GibiMainWindow", tmp_path: Path) -> None:
    from gi.repository import Gio

    book = tmp_path / "pages.cbz"
    with ZipFile(book, "w") as archive:
        archive.writestr("1.png", _png(2, 3))
        archive.writestr("2.png", _png(2, 3))

    window.open_file(Gio.File.new_for_path(str(book)))
    for button in (window.page_selector, window.menu_button):
        assert button.grab_focus()
        assert not _activate_shortcut(window, "space")

    assert _activate_shortcut(window, "Right")
    assert window.reader == Reader(2, 1)
    assert _activate_shortcut(window, "Home")
    assert window.scroller.grab_focus()
    assert _activate_shortcut(window, "space")
    assert _activate_shortcut(window, "space")
    assert window.reader == Reader(2, 1)


def test_page_selector_and_home_shortcut(window: "GibiMainWindow", book: Path) -> None:
    from gi.repository import Gio

    window.open_file(Gio.File.new_for_path(str(book)))
    assert window.activate_action("win.go-to", None)
    assert window.page_popover.get_visible()
    window.page_input.set_text("4")
    assert not window.go_button.get_sensitive()
    window.page_input.emit("activate")
    assert window.reader == Reader(3)

    window.page_input.set_text("3")
    assert window.go_button.get_sensitive()
    window.page_input.emit("activate")
    assert window.reader == Reader(3, 2)
    assert window.page_indicator.get_text() == "3 / 3"
    assert not window.page_popover.get_visible()

    assert window.activate_action("win.go-to", None)
    assert window.page_popover.get_visible()
    assert not _activate_shortcut(window, "Home")
    assert window.reader == Reader(3, 2)

    window.page_popover.popdown()
    assert _activate_shortcut(window, "Home")
    assert window.reader == Reader(3)


def test_fullscreen_header(window: "GibiMainWindow", monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_fullscreen_menu_shortcut(
    window: "GibiMainWindow", book: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from gi.repository import Gio

    window.open_file(Gio.File.new_for_path(str(book)))
    assert not _activate_shortcut(window, "F10")

    monkeypatch.setattr(window, "is_fullscreen", lambda: True)
    window.notify("fullscreened")
    assert _activate_shortcut(window, "F10")
    assert window.menu_button.get_active()
    assert window.toolbar_view.get_reveal_top_bars()
    assert not window._exit_fullscreen(window, None)

    window.menu_button.popdown()
    assert not window.toolbar_view.get_reveal_top_bars()

    # Simulate the focus restored by a dialog opened from the menu.
    assert window.menu_button.grab_focus()
    window.notify("visible-dialog")
    assert window.get_focus() == window.scroller


def test_fullscreen_touch(
    window: "GibiMainWindow", book: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from gi.repository import Adw, Gdk, Gio, Gtk

    window.open_file(Gio.File.new_for_path(str(book)))
    toolbar = window.toolbar_view
    touch = next(
        controller
        for controller in window.observe_controllers()
        if isinstance(controller, Gtk.GestureClick) and controller.get_touch_only()
    )
    motion = Mock(spec=Gtk.EventControllerMotion)
    device = motion.get_current_event_device.return_value

    # Touch can start in the menu before fullscreen is requested.
    touch.emit("pressed", 1, 100, 100)
    monkeypatch.setattr(window, "is_fullscreen", lambda: True)
    window.notify("fullscreened")
    assert toolbar.get_top_bar_style() == Adw.ToolbarStyle.RAISED
    assert toolbar.get_reveal_top_bars()

    device.get_source.return_value = Gdk.InputSource.MOUSE
    window._pointer_moved(motion, 100, 150)
    assert not toolbar.get_reveal_top_bars()

    touch.emit("pressed", 1, 100, 100)
    touch.emit("released", 1, 100, 100)
    device.get_source.return_value = Gdk.InputSource.TOUCHSCREEN
    window._pointer_moved(motion, 100, 150)
    window._pointer_left(motion)
    assert toolbar.get_reveal_top_bars()

    window.page_selector.popup()
    device.get_source.return_value = Gdk.InputSource.MOUSE
    window._pointer_moved(motion, 100, 150)
    assert toolbar.get_reveal_top_bars()
    window.page_selector.popdown()
    assert not toolbar.get_reveal_top_bars()

    touch.emit("pressed", 1, 100, 100)
    monkeypatch.setattr(window, "is_fullscreen", lambda: False)
    window.notify("fullscreened")
    assert toolbar.get_top_bar_style() == Adw.ToolbarStyle.FLAT

    monkeypatch.setattr(window, "is_fullscreen", lambda: True)
    window.notify("fullscreened")
    assert not toolbar.get_reveal_top_bars()


def test_external_open_and_window_actions(
    app: "GibiApplication", window: "GibiMainWindow", book: Path
) -> None:
    from gi.repository import Gio, GLib

    from gibi.window import GibiMainWindow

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
    assert isinstance(other, GibiMainWindow)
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


def test_encrypted_member_recovery(window: "GibiMainWindow", book: Path) -> None:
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
    app: "GibiApplication", window: "GibiMainWindow", book: Path
) -> None:
    from gi.repository import Gio, GLib

    from gibi.window import GibiMainWindow

    app.activate_action("new-window", None)
    other = next(item for item in app.get_windows() if item != window)
    assert isinstance(other, GibiMainWindow)
    assert other.get_mapped()

    other.open_file(Gio.File.new_for_path(str(book)))
    assert other.comic is not None

    # Keep a sibling mapped to test release while the application stays alive.
    # The Python wrapper can disappear while GTK still retains native objects.
    wrapper = weakref.ref(other)
    native = other.weak_ref()
    picture = other.picture.weak_ref()

    assert other.activate_action("win.close", None)
    del other

    # Let GTK process pending work before checking for retained references.
    context = GLib.MainContext.default()
    while context.iteration(False):
        pass

    gc.collect()
    assert wrapper() is None
    assert native() is None
    assert picture() is None
    assert app.get_windows() == [window]
    assert window.get_mapped()
