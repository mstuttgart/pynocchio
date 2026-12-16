"""Application lifecycle management."""

import gi

from nocchio.window import NocchioMainWindow

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw  # noqa: E402  # pyright: ignore[reportMissingModuleSource]

APPLICATION_ID = "io.github.mstuttgart.Nocchio"


class NocchioApplication(Adw.Application):
    """Main application class."""

    def __init__(self) -> None:
        super().__init__(application_id=APPLICATION_ID)

    def do_activate(self) -> None:
        """Activate the application."""
        window = self.get_active_window()

        if window is None:
            window = NocchioMainWindow(application=self)

        window.present()
