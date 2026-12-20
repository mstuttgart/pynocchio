"""Application lifecycle management."""

from collections.abc import Sequence

import gi

from pynocchio.i18n import _
from pynocchio.window import GENERAL_SHORTCUTS, PynocchioMainWindow

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402  # pyright: ignore[reportMissingModuleSource]

APPLICATION_ID = "io.github.mstuttgart.Pynocchio"


class PynocchioApplication(Adw.Application):
    def __init__(self) -> None:
        super().__init__(application_id=APPLICATION_ID, flags=Gio.ApplicationFlags.HANDLES_OPEN)

        new_window = Gio.SimpleAction.new("new-window", None)
        new_window.connect("activate", lambda *_: PynocchioMainWindow(application=self).present())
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
            f"/io/github/mstuttgart/Pynocchio/{APPLICATION_ID}.metainfo.xml"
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
        """Activate the application."""

        window = self.get_active_window()

        if window is None:
            window = PynocchioMainWindow(application=self)

        window.present()

    def do_open(self, files: Sequence[Gio.File], n_files: int, hint: str) -> None:
        empty = [
            window
            for window in self.get_windows()
            if isinstance(window, PynocchioMainWindow) and window.comic is None
        ]

        for file in files:
            window = empty.pop(0) if empty else PynocchioMainWindow(application=self)
            window.open_file(file)
            window.present()

    def do_window_removed(self, window: Gtk.Window) -> None:
        if isinstance(window, PynocchioMainWindow):
            window.release_resources()

        Adw.Application.do_window_removed(self, window)
