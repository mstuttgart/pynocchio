"""Application lifecycle management."""

import gi

from pynocchio.window import PynocchioMainWindow

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib  # noqa: E402  # pyright: ignore[reportMissingModuleSource]

APPLICATION_ID = "io.github.mstuttgart.Pynocchio"


class PynocchioApplication(Adw.Application):
    """Main application class."""

    def __init__(self) -> None:
        super().__init__(application_id=APPLICATION_ID)

        about = Gio.SimpleAction.new("about", None)
        about.connect("activate", self._show_about)
        self.add_action(about)

    def _show_about(self, action: Gio.SimpleAction, parameter: GLib.Variant | None) -> None:
        dialog = Adw.AboutDialog.new_from_appdata(
            f"/io/github/mstuttgart/Pynocchio/{APPLICATION_ID}.metainfo.xml"
        )
        dialog.set_copyright("Copyright © 2014-2025 Michell Stuttgart")
        dialog.set_developers(["Michell Stuttgart"])
        dialog.add_credit_section(
            "Contributors",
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
