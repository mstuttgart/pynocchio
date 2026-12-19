# Architecture

Use the existing Python 3.12+ / GTK4 / libadwaita / PyGObject stack, GtkBuilder, GResource and Meson. uv and Just support development. Keep the source layout flat until growth justifies packages.

## Initial responsibilities
- `application.py`: application lifecycle and global actions.
- `window.py`: window, actions, file selection, rendering and simple coordination.
- `comic.py` (`Comic`): owns a `tarfile` archive for uncompressed CBT or a `zipfile` archive for CBZ. Both expose `page_count`, `read_page(index)` and `close()` without GTK. Filter regular TAR files before applying shared image filtering and natural ordering. Keep entry objects so duplicate names remain distinct. Read only the requested entry, then close its stream.
- `reader.py` (`Reader`): current page and navigation bounds, independent of GTK and archive implementation.

Use GDK/GTK for image decoding/display. Prefer composition and explicit ownership. Do not introduce a controller, generic provider interface, service layer, event bus, DI framework or plugin system before a concrete need is demonstrated. Revisit the comic contract when adding CBR, CB7 or PDF.

## Proportionate quality
Handle malformed inputs and expected failures; avoid extracting untrusted archive paths. Read one page at a time, and release resources when replacing comics. Keep UI work responsive; a synchronous first prototype is acceptable only as an explicitly documented temporary limitation. Reassess robustness before stable release. Introduce resource limits, asynchronous loading or bounded caching only when justified by observed issues. No speculative performance targets or complex concurrency frameworks. Validate with representative comics.

Use focused unit tests for comic and navigation behavior, plus manual GUI checks. No new runtime or development dependency without approval. Keep installation working with Meson; validate Flatpak early. CBR, CB7 and PDF backend decisions remain open.
