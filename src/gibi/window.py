"""Main application window."""

from collections.abc import Callable
from pathlib import Path
from tarfile import TarError
from weakref import WeakMethod
from zipfile import BadZipFile

import gi
from py7zr.exceptions import AbsolutePathError, ArchiveError, PasswordRequired
from rarfile.errors import Error as RarError

from gibi.comic import Comic
from gibi.i18n import _
from gibi.reader import Reader

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

GENERAL_SHORTCUTS = (
    ("app.new-window", _("New Window"), "<Control>n"),
    ("win.open", _("Open Comic"), "<Control>o"),
    ("win.fullscreen", _("Toggle Fullscreen"), "F11"),
    ("win.shortcuts", _("Keyboard Shortcuts"), "<Control>question"),
    ("win.close", _("Close Window"), "<Control>w"),
    ("app.quit", _("Quit"), "<Control>q"),
)

_NAVIGATION_SHORTCUTS = (
    ("previous", _("Previous Page"), "Left <Shift>space"),
    ("next", _("Next Page"), "Right space"),
    ("first", _("First Page"), "Home"),
    ("last", _("Last Page"), "End"),
    ("go-to", _("Go to Page"), "<Control>g"),
)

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


class PagePicture(Gtk.Picture):
    """Let the viewport measure the scrolling axis from the fitted axis."""

    __gtype_name__ = "GibiPagePicture"

    fit_height = False

    def do_get_request_mode(self) -> Gtk.SizeRequestMode:
        if self.fit_height:
            return Gtk.SizeRequestMode.WIDTH_FOR_HEIGHT

        return Gtk.SizeRequestMode.HEIGHT_FOR_WIDTH


def _weak_callback[T](method: Callable[..., T], *bound: object, expired: T) -> Callable[..., T]:
    """Keep window-owned actions and widgets from retaining their window.

    Hold the bound method weakly but retain the arguments prepended to GTK's
    arguments. If the receiver is gone, return expired (False to let a
    shortcut propagate, None for callbacks without a result).
    """
    reference = WeakMethod(method)

    def invoke(*args: object) -> T:
        callback = reference()
        if callback is None:
            return expired

        return callback(*bound, *args)

    return invoke


@Gtk.Template(resource_path="/io/github/mstuttgart/Gibi/ui/window.ui")
class GibiMainWindow(Adw.ApplicationWindow):
    """Own one window's comic, displayed page and reading controls."""

    __gtype_name__ = "GibiMainWindow"

    def __init__(self, application: Adw.Application) -> None:
        super().__init__(application=application)

        self.comic: Comic | None = None
        self.reader: Reader | None = None

        self.context_menu = Gtk.PopoverMenu.new_from_model(self.primary_menu)
        self.context_menu.set_has_arrow(False)
        self.context_menu.set_parent(self.stack)

        click = Gtk.GestureClick(button=Gdk.BUTTON_SECONDARY)
        click.connect("pressed", _weak_callback(self._show_context_menu, expired=None))
        self.stack.add_controller(click)

        for name, callback in (
            ("open", self._choose),
            ("shortcuts", self._show_shortcuts),
            ("close", self._close),
        ):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", _weak_callback(callback, expired=None))
            self.add_action(action)

        fit = Gio.SimpleAction.new_stateful(
            "fit", GLib.VariantType.new("s"), GLib.Variant("s", "window")
        )
        fit.connect("change-state", _weak_callback(self._change_fit, expired=None))
        self.add_action(fit)

        self._setup_fullscreen()
        self._setup_navigation()

        self.page_popover.connect("map", _weak_callback(self._prepare_page_input, expired=None))
        self.page_input.connect("changed", _weak_callback(self._validate_page_input, expired=None))
        self.page_input.connect("activate", _weak_callback(self._confirm_page, expired=None))
        self.go_button.connect("clicked", _weak_callback(self._confirm_page, expired=None))

    toolbar_view = Gtk.Template.Child()
    header_bar = Gtk.Template.Child()
    primary_menu = Gtk.Template.Child()
    menu_button = Gtk.Template.Child()
    comic_title = Gtk.Template.Child()
    navigation = Gtk.Template.Child()
    page_popover = Gtk.Template.Child()
    page_input = Gtk.Template.Child()
    go_button = Gtk.Template.Child()
    page_indicator = Gtk.Template.Child()
    page_selector = Gtk.Template.Child()
    scroller = Gtk.Template.Child()
    viewport = Gtk.Template.Child()
    picture = Gtk.Template.Child()
    stack = Gtk.Template.Child()
    overlay = Gtk.Template.Child()

    def _close(self, *_: object) -> None:
        self.close()

    def _change_fit(self, action: Gio.SimpleAction, value: GLib.Variant) -> None:
        mode = value.get_string()
        if mode not in ("window", "width", "height"):
            return

        # PagePicture derives height from fitted width and vice versa.
        # Allow natural size on the scrolling axis only. Fitting the whole
        # page uses the minimum size on both axes.
        self.picture.fit_height = mode == "height"
        self.picture.queue_resize()

        policy = Gtk.ScrollablePolicy
        self.viewport.set_hscroll_policy(policy.NATURAL if mode == "height" else policy.MINIMUM)
        self.viewport.set_vscroll_policy(policy.NATURAL if mode == "width" else policy.MINIMUM)
        action.set_state(value)

    def _setup_fullscreen(self) -> None:
        self.add_action(Gio.PropertyAction.new("fullscreen", self, "fullscreened"))
        self.connect("notify::fullscreened", self._fullscreen_changed)
        self.connect("notify::visible-dialog", _weak_callback(self._dialog_changed, expired=None))
        self._pointer_in_header = False
        self._using_touch = False

        # Observe the press before child widgets handle it, without claiming the sequence.
        touch = Gtk.GestureClick(touch_only=True)
        touch.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        touch.connect("pressed", _weak_callback(self._touch_pressed, expired=None))
        self.add_controller(touch)

        motion = Gtk.EventControllerMotion()
        motion.connect("enter", _weak_callback(self._pointer_entered, expired=None))
        motion.connect("motion", _weak_callback(self._pointer_moved, expired=None))
        motion.connect("leave", _weak_callback(self._pointer_left, expired=None))
        self.toolbar_view.add_controller(motion)

        self.menu_button.connect(
            "notify::active", _weak_callback(self._update_header, expired=None)
        )
        self.page_selector.connect(
            "notify::active", _weak_callback(self._update_header, expired=None)
        )

        controller = Gtk.ShortcutController()
        controller.add_shortcut(
            Gtk.Shortcut.new(
                Gtk.KeyvalTrigger.new(Gdk.KEY_Escape, Gdk.ModifierType(0)),
                Gtk.CallbackAction.new(_weak_callback(self._exit_fullscreen, expired=False)),
            )
        )
        controller.add_shortcut(
            Gtk.Shortcut.new(
                Gtk.KeyvalTrigger.new(Gdk.KEY_F10, Gdk.ModifierType(0)),
                Gtk.CallbackAction.new(_weak_callback(self._fullscreen_menu, expired=False)),
            )
        )
        self.add_controller(controller)

    def _touch_pressed(self, *_: object) -> None:
        """Keep controls available across touch release and fullscreen entry."""
        self._using_touch = True
        self._update_header()

    def _fullscreen_changed(self, *_: object) -> None:
        self._pointer_in_header = False
        fullscreen = self.is_fullscreen()
        if not fullscreen:
            self._using_touch = False

        self.toolbar_view.set_top_bar_style(
            Adw.ToolbarStyle.RAISED if fullscreen else Adw.ToolbarStyle.FLAT
        )
        self.toolbar_view.set_extend_content_to_top_edge(fullscreen)
        self._update_header()

    def _pointer_moved(self, controller: Gtk.EventControllerMotion, x: float, y: float) -> None:
        # Touch can also generate pointer crossings and motion.
        device = controller.get_current_event_device()
        if device is not None and device.get_source() == Gdk.InputSource.MOUSE:
            self._using_touch = False

        self._pointer_entered(controller, x, y)

    def _pointer_entered(self, controller: Gtk.EventControllerMotion, x: float, y: float) -> None:
        if not self.is_fullscreen():
            return

        self._pointer_in_header = y <= 3 or (
            self.toolbar_view.get_reveal_top_bars() and y < self.header_bar.get_height()
        )
        self._update_header()

    def _pointer_left(self, controller: Gtk.EventControllerMotion) -> None:
        self._pointer_in_header = False
        self._update_header()

    def _update_header(self, *_: object) -> None:
        self.toolbar_view.set_reveal_top_bars(
            not self.is_fullscreen()
            or self._using_touch
            or self._pointer_in_header
            or self.menu_button.get_active()
            or self.page_selector.get_active()
        )

    def _interaction_active(self) -> bool:
        return (
            self.get_visible_dialog() is not None
            or self.page_popover.get_visible()
            or self.context_menu.get_visible()
            or self.menu_button.get_active()
        )

    def _dialog_changed(self, *_: object) -> None:
        """Avoid restoring focus to a menu button hidden while a dialog was open."""
        focus = self.get_focus()
        if (
            self.get_visible_dialog() is None
            and not self.toolbar_view.get_reveal_top_bars()
            and focus is not None
            and focus.is_ancestor(self.header_bar)
        ):
            self.stack.child_focus(Gtk.DirectionType.TAB_FORWARD)

    def _fullscreen_menu(self, widget: Gtk.Widget, args: GLib.Variant | None) -> bool:
        """Handle F10 only when GTK cannot reach the hidden primary menu."""
        if (
            not self.is_fullscreen()
            or self.toolbar_view.get_reveal_top_bars()
            or self._interaction_active()
        ):
            return False

        self.toolbar_view.set_reveal_top_bars(True)
        self.menu_button.popup()

        return True

    def _exit_fullscreen(self, widget: Gtk.Widget, args: GLib.Variant | None) -> bool:
        """Defer Escape to active dialogs, menus and the page selector."""
        if not self.is_fullscreen() or self._interaction_active():
            return False

        self.unfullscreen()

        return True

    def _setup_navigation(self) -> None:
        controller = Gtk.ShortcutController()
        # Capture reading keys before focused widgets can consume them.
        # _read_shortcut decides when to leave them to the current interaction.
        controller.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        self.navigation_actions: dict[str, Gio.SimpleAction] = {}

        for name, _title, accelerators in _NAVIGATION_SHORTCUTS:
            action = Gio.SimpleAction.new(name, None)
            action.set_enabled(False)
            action.connect("activate", _weak_callback(self._navigate, expired=None))
            self.add_action(action)
            self.navigation_actions[name] = action

            for accelerator in accelerators.split():
                callback = Gtk.CallbackAction.new(
                    _weak_callback(self._read_shortcut, action, accelerator, expired=False)
                )
                trigger = Gtk.ShortcutTrigger.parse_string(accelerator)
                controller.add_shortcut(Gtk.Shortcut.new(trigger, callback))

        self.add_controller(controller)

    def _read_shortcut(
        self,
        action: Gio.SimpleAction,
        accelerator: str,
        widget: Gtk.Widget,
        args: GLib.Variant | None,
    ) -> bool:
        """Leave button activation, text input and active popups or dialogs to GTK.

        Otherwise consume the key even at a page boundary where the action
        is disabled. The result indicates key handling, not a page change.
        """
        focus = self.get_focus()
        if (
            self.reader is None
            or self._interaction_active()
            or isinstance(focus, Gtk.Text)
            or (accelerator == "space" and isinstance(focus, Gtk.Button))
        ):
            return False

        action.activate(None)

        return True

    def _show_shortcuts(self, action: Gio.SimpleAction, parameter: GLib.Variant | None) -> None:
        dialog = Adw.ShortcutsDialog()
        general = Adw.ShortcutsSection.new(_("General"))
        navigation = Adw.ShortcutsSection.new(_("Navigation"))

        for name, title, _accelerator in GENERAL_SHORTCUTS:
            general.add(Adw.ShortcutsItem.new_from_action(title, name))

        for _name, title, accelerators in _NAVIGATION_SHORTCUTS:
            navigation.add(Adw.ShortcutsItem.new(title, accelerators))

        dialog.add(general)
        dialog.add(navigation)
        dialog.present(self)

    def _show_context_menu(self, gesture: Gtk.GestureClick, count: int, x: float, y: float) -> None:
        point = Gdk.Rectangle()
        point.x, point.y = int(x), int(y)
        point.width = point.height = 1

        self.context_menu.set_pointing_to(point)
        self.context_menu.popup()

    def _choose(self, action: Gio.SimpleAction, parameter: GLib.Variant | None) -> None:
        comics = Gtk.FileFilter()
        comics.set_name(_("Comic books (*.cbz, *.cbr, *.cbt, *.cb7)"))

        for suffix in ("cbz", "cbr", "cbt", "cb7"):
            comics.add_suffix(suffix)

        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(comics)

        dialog = Gtk.FileDialog(title=_("Open Comic"), filters=filters)
        dialog.open(self, None, self._chosen)

    def _chosen(self, dialog: Gtk.FileDialog, result: Gio.AsyncResult) -> None:
        try:
            file = dialog.open_finish(result)
        except GLib.Error as error:
            if not error.matches(Gtk.DialogError.quark(), Gtk.DialogError.DISMISSED):
                self.overlay.add_toast(Adw.Toast(title=_("Could not select a comic")))

            return

        self.open_file(file)

    def open_file(self, file: Gio.File) -> None:
        """Replace the comic only after displaying the local file's first page.

        Keep the current comic on handled open or display failures. Close a
        failed candidate after a first-page error, or close the previous
        comic before taking ownership of the successful candidate.
        """
        local_path = file.get_path()

        if local_path is None:
            self.overlay.add_toast(Adw.Toast(title=_("Choose a local comic file")))
            return

        path = Path(local_path)

        try:
            comic = Comic(path)
        except _COMIC_ERRORS:
            self.overlay.add_toast(Adw.Toast(title=_("Could not open comic or no supported pages")))
            return

        if not self._show_page(comic, Reader(comic.page_count)):
            comic.close()
            return

        if self.comic is not None:
            self.comic.close()

        self.comic = comic
        self.comic_title.set_text(path.stem)
        self.navigation.set_visible(True)

    def _navigate(self, action: Gio.SimpleAction, parameter: GLib.Variant | None) -> None:
        reader = self.reader
        if reader is None:
            return

        match action.get_name():
            case "previous":
                self._navigate_to(reader.move(-1))
            case "next":
                self._navigate_to(reader.move(1))
            case "first":
                self._navigate_to(Reader(reader.page_count))
            case "last":
                self._navigate_to(Reader(reader.page_count, reader.page_count - 1))
            case "go-to":
                self.toolbar_view.set_reveal_top_bars(True)
                self.page_selector.popup()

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
        """Try a proposed position without reloading the current page."""
        if self.comic is not None and target != self.reader:
            self._show_page(self.comic, target)

    def _show_page(self, comic: Comic, reader: Reader) -> bool:
        """Return whether the requested page was displayed.

        Handled read or decode errors leave the displayed page and position
        unchanged. On success, update the reader, image and navigation controls
        and reset scrolling. The caller manages the comic's lifetime.
        """
        try:
            data = comic.read_page(reader.index)
            texture = Gdk.Texture.new_from_bytes(GLib.Bytes.new(data))
        except (*_COMIC_ERRORS, GLib.Error):
            self.overlay.add_toast(Adw.Toast(title=_("Could not read this page")))
            return False

        self.reader = reader
        self.picture.set_paintable(texture)
        self.stack.set_visible_child(self.scroller)
        self.scroller.get_hadjustment().set_value(0)
        self.scroller.get_vadjustment().set_value(0)

        self.page_indicator.set_text(f"{reader.page_number} / {reader.page_count}")
        for name in ("previous", "first"):
            self.navigation_actions[name].set_enabled(reader.page_number > 1)

        for name in ("next", "last"):
            self.navigation_actions[name].set_enabled(reader.page_number < reader.page_count)

        self.navigation_actions["go-to"].set_enabled(True)

        return True

    def release_resources(self) -> None:
        """Release the comic and image and detach the manually parented menu.

        Call on window removal only. The reader is not reset for reuse.
        """
        # The native PropertyAction targets its own window. Weak Python
        # callbacks alone cannot break this reference cycle.
        self.remove_action("fullscreen")
        self.context_menu.unparent()

        if self.comic is not None:
            self.comic.close()
            self.comic = None

        self.picture.set_paintable(None)
