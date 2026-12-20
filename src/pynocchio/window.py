"""Main application window"""

from pathlib import Path
from tarfile import TarError
from zipfile import BadZipFile

import gi
from py7zr.exceptions import AbsolutePathError, ArchiveError, PasswordRequired
from rarfile.errors import Error as RarError

from pynocchio.comic import Comic
from pynocchio.reader import Reader

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

_COMIC_ERRORS = (
    OSError,
    BadZipFile,
    TarError,
    RarError,
    ArchiveError,
    PasswordRequired,
    AbsolutePathError,
    ValueError,
)


@Gtk.Template(resource_path="/io/github/mstuttgart/Pynocchio/ui/window.ui")
class PynocchioMainWindow(Adw.ApplicationWindow):
    __gtype_name__ = "PynocchioMainWindow"

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application)

        self.comic: Comic | None = None
        self.reader: Reader | None = None

        self.context_menu = Gtk.PopoverMenu.new_from_model(self.primary_menu)
        self.context_menu.set_has_arrow(False)
        self.context_menu.set_parent(self.stack)

        click = Gtk.GestureClick(button=Gdk.BUTTON_SECONDARY)
        click.connect("pressed", self._show_context_menu)
        self.stack.add_controller(click)

        self.header_open_button.connect("clicked", self._choose)
        self.open_button.connect("clicked", self._choose)
        self.previous_button.connect("clicked", self._navigate, -1)
        self.next_button.connect("clicked", self._navigate, 1)
        self.page_popover.connect("map", self._prepare_page_input)
        self.page_input.connect("changed", self._validate_page_input)
        self.page_input.connect("activate", self._confirm_page)
        self.go_button.connect("clicked", self._confirm_page)
        self.connect("close-request", self._close)

    primary_menu = Gtk.Template.Child()
    header_open_button = Gtk.Template.Child()
    open_button = Gtk.Template.Child()
    comic_title = Gtk.Template.Child()
    navigation = Gtk.Template.Child()
    page_popover = Gtk.Template.Child()
    page_input = Gtk.Template.Child()
    go_button = Gtk.Template.Child()
    page_indicator = Gtk.Template.Child()
    previous_button = Gtk.Template.Child()
    next_button = Gtk.Template.Child()
    picture = Gtk.Template.Child()
    stack = Gtk.Template.Child()
    overlay = Gtk.Template.Child()

    def _show_context_menu(self, gesture: Gtk.GestureClick, count: int, x: float, y: float) -> None:
        point = Gdk.Rectangle()
        point.x, point.y = int(x), int(y)
        point.width = point.height = 1

        self.context_menu.set_pointing_to(point)
        self.context_menu.popup()

    def _choose(self, button: Gtk.Button) -> None:
        comics = Gtk.FileFilter()
        comics.set_name("Comic books (*.cbz, *.cbr, *.cbt, *.cb7)")

        for suffix in ("cbz", "cbr", "cbt", "cb7"):
            comics.add_suffix(suffix)

        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(comics)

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
            self.overlay.add_toast(Adw.Toast(title="Choose a local comic file"))
            return

        self._open(Path(path))

    def _open(self, path: Path) -> None:
        try:
            comic = Comic(path)
        except _COMIC_ERRORS:
            self.overlay.add_toast(Adw.Toast(title="Could not open comic or no supported pages"))
            return

        if not self._show_page(comic, Reader(comic.page_count)):
            comic.close()
            return

        if self.comic is not None:
            self.comic.close()

        self.comic = comic
        self.comic_title.set_text(path.stem)
        self.navigation.set_visible(True)

    def _navigate(self, button: Gtk.Button, offset: int) -> None:
        if self.reader is not None:
            self._navigate_to(self.reader.move(offset))

    def _prepare_page_input(self, popover: Gtk.Popover) -> None:
        if self.reader is None:
            return

        self.page_input.set_text(str(self.reader.page_number))
        self.page_input.grab_focus()
        self.page_input.select_region(0, -1)

    def _validate_page_input(self, entry: Gtk.Entry) -> None:
        valid = self.reader is not None and self.reader.select_page(entry.get_text()) is not None
        self.go_button.set_sensitive(valid)

    def _confirm_page(self, widget: Gtk.Widget) -> None:
        if self.reader is None:
            return

        target = self.reader.select_page(self.page_input.get_text())

        if target is None:
            return

        self.page_popover.popdown()
        self._navigate_to(target)

    def _navigate_to(self, target: Reader) -> None:
        if self.comic is not None and target != self.reader:
            self._show_page(self.comic, target)

    def _show_page(self, comic: Comic, reader: Reader) -> bool:
        try:
            data = comic.read_page(reader.index)
            texture = Gdk.Texture.new_from_bytes(GLib.Bytes.new(data))
        except (*_COMIC_ERRORS, GLib.Error):
            self.overlay.add_toast(Adw.Toast(title="Could not read this page"))
            return False

        self.reader = reader
        self.picture.set_paintable(texture)
        self.stack.set_visible_child(self.picture)

        self.page_indicator.set_text(f"{reader.page_number} / {reader.page_count}")
        self.previous_button.set_sensitive(reader.page_number > 1)
        self.next_button.set_sensitive(reader.page_number < reader.page_count)

        return True

    def _close(self, window: Gtk.Window) -> bool:
        self.context_menu.unparent()

        if self.comic is not None:
            self.comic.close()

        return False
