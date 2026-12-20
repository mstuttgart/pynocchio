"""Exercise window actions when the compiled resources and a display are available."""

from pathlib import Path
from zipfile import ZipFile

import gi
import pytest

from pynocchio.reader import Reader


def test_navigation_actions_preserve_state_on_load_failure(tmp_path: Path) -> None:
    if not Path("build/pynocchio.gresource").exists():
        pytest.skip("Requires built application resources")

    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, GdkPixbuf, Gio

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
        actions["next"].activate(None)
        assert window.reader == Reader(3)
        assert window.picture.get_paintable() == picture
        assert actions["next"].get_enabled()

        actions["last"].activate(None)
        assert window.reader == Reader(3, 2)
        assert not actions["next"].get_enabled()

        actions["first"].activate(None)
        assert window.reader == Reader(3)
    finally:
        window.close()
