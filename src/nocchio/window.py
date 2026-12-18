"""Main application window"""

from pathlib import Path
from zipfile import BadZipFile

import gi

from nocchio.document import Document
from nocchio.reader import Reader

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402


@Gtk.Template(resource_path="/io/github/mstuttgart/Nocchio/ui/window.ui")
class NocchioMainWindow(Adw.ApplicationWindow):
    """MainWindow of application"""

    __gtype_name__ = "NocchioMainWindow"

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application)

        self.document: Document | None = None
        self.reader: Reader | None = None
        self.header_open_button.connect("clicked", self._choose)
        self.open_button.connect("clicked", self._choose)
        self.previous_button.connect("clicked", self._navigate, -1)
        self.next_button.connect("clicked", self._navigate, 1)
        self.connect("close-request", self._close)

    header_open_button = Gtk.Template.Child()
    open_button = Gtk.Template.Child()
    previous_button = Gtk.Template.Child()
    next_button = Gtk.Template.Child()
    picture = Gtk.Template.Child()
    stack = Gtk.Template.Child()
    overlay = Gtk.Template.Child()

    def _choose(self, button: Gtk.Button) -> None:
        cbz = Gtk.FileFilter()
        cbz.set_name("Comic books (*.cbz)")
        cbz.add_suffix("cbz")
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(cbz)
        dialog = Gtk.FileDialog(title="Open Comic", filters=filters)
        dialog.open(self, None, self._chosen)

    def _chosen(self, dialog: Gtk.FileDialog, result: Gio.AsyncResult) -> None:
        try:
            path = dialog.open_finish(result).get_path()
        except GLib.Error as error:
            if not error.matches(Gtk.DialogError.quark(), Gtk.DialogError.DISMISSED):
                self.overlay.add_toast(Adw.Toast(title="Could not select a comic"))
            return
        if path is None:
            self.overlay.add_toast(Adw.Toast(title="Choose a local CBZ file"))
            return
        self._open(Path(path))

    def _open(self, path: Path) -> None:
        try:
            document = Document(path)
        except (OSError, BadZipFile, ValueError):
            self.overlay.add_toast(Adw.Toast(title="Could not open CBZ or no supported pages"))
            return
        if not self._show_page(document, Reader(document.page_count)):
            document.close()
            return
        if self.document is not None:
            self.document.close()
        self.document = document

    def _navigate(self, button: Gtk.Button, offset: int) -> None:
        if self.document is None or self.reader is None:
            return
        target = self.reader.move(offset)
        if target != self.reader:
            self._show_page(self.document, target)

    def _show_page(self, document: Document, reader: Reader) -> bool:
        try:
            data = document.read_page(reader.index)
            texture = Gdk.Texture.new_from_bytes(GLib.Bytes.new(data))
        except (OSError, BadZipFile, GLib.Error, ValueError):
            self.overlay.add_toast(Adw.Toast(title="Could not read this page"))
            return False
        self.reader = reader
        self.picture.set_paintable(texture)
        self.stack.set_visible_child(self.picture)
        self.previous_button.set_sensitive(reader.index > 0)
        self.next_button.set_sensitive(reader.index + 1 < reader.page_count)
        return True

    def _close(self, window: Gtk.Window) -> bool:
        if self.document is not None:
            self.document.close()
        return False
