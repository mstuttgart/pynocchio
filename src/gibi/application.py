"""Application lifecycle management."""

from collections.abc import Sequence

import gi

from gibi.i18n import _
from gibi.window import GENERAL_SHORTCUTS, GibiMainWindow

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402  # pyright: ignore[reportMissingModuleSource]

APPLICATION_ID = "io.github.mstuttgart.Gibi"


class GibiApplication(Adw.Application):
    """Manage reading windows and application-wide actions."""

    def __init__(self) -> None:
        super().__init__(application_id=APPLICATION_ID, flags=Gio.ApplicationFlags.HANDLES_OPEN)

        new_window = Gio.SimpleAction.new("new-window", None)
        new_window.connect("activate", lambda *_: GibiMainWindow(application=self).present())
        self.add_action(new_window)

        about = Gio.SimpleAction.new("about", None)
        about.connect("activate", self._show_about)
        self.add_action(about)

        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda *_: self.quit())
        self.add_action(quit_action)

        for action, _title, accelerator in GENERAL_SHORTCUTS:
            self.set_accels_for_action(action, [accelerator])

    def _show_about(self, action: Gio.SimpleAction, parameter: GLib.Variant | None) -> None:
        dialog = Adw.AboutDialog.new_from_appdata(
            f"/io/github/mstuttgart/Gibi/{APPLICATION_ID}.metainfo.xml"
        )

        dialog.set_copyright("Copyright © 2014-2025 Michell Stuttgart")
        dialog.set_developers(["Michell Stuttgart"])
        dialog.add_credit_section(
            _("Contributors"),
            [
                "Benjamin Faguer",
                "I-am-me",
                "iury",
                "Jellby",
                "Jonatas Freitas",
                "kRkk",
                "LegendL3n",
                "Matias Kainulainen",
                "Nidhi Jain",
                "Rafael Jaques",
                "Rodrigo Ferreira",
                "Samuel Gaist",
                "Sarp Basaraner",
                "Søren Howe Gersager",
                "Tocive",
                "Vincent Bermel",
            ],
        )

        dialog.present(self.get_active_window())

    def do_activate(self) -> None:
        """Present the active window or create one if none is active."""

        window = self.get_active_window()

        if window is None:
            window = GibiMainWindow(application=self)

        window.present()

    def do_open(self, files: Sequence[Gio.File], n_files: int, hint: str) -> None:
        """Present a separate window for each file, even after a handled open error.

        Reuse each initially empty window at most once per request.
        """
        empty = [
            window
            for window in self.get_windows()
            if isinstance(window, GibiMainWindow) and window.comic is None
        ]

        for file in files:
            window = empty.pop(0) if empty else GibiMainWindow(application=self)
            window.open_file(file)
            window.present()

    def do_window_removed(self, window: Gtk.Window) -> None:
        """Release reading resources when GTK removes a window from the application."""
        if isinstance(window, GibiMainWindow):
            window.release_resources()

        Adw.Application.do_window_removed(self, window)
