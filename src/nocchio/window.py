"""Main application window"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gtk  # noqa: E402  # pyright: ignore[reportMissingModuleSource]


@Gtk.Template(resource_path="/io/github/mstuttgart/Nocchio/ui/window.ui")
class NocchioMainWindow(Adw.ApplicationWindow):
    """MainWindow of application"""

    __gtype_name__ = "NocchioMainWindow"

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application)
