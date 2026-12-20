# Architecture

Use the existing Python 3.12+ / GTK4 / libadwaita / PyGObject stack, GtkBuilder, GResource and Meson. uv and Just support development. Keep the source layout flat until growth justifies packages.

## Initial responsibilities
- `application.py`: single-instance activation, native GApplication file opening and global actions. Each external file gets an empty or new window. GTK removes the window from the application when it closes, triggering resource cleanup.
- `window.py`: each window owns its comic, reader, texture, scroll position, fitting mode, fullscreen state and reading actions. The file chooser and external opens share the same loading path.
- `comic.py` (`Comic`) owns one `Archive`. It selects `Cbz` for `.cbz`, `Cbr` for `.cbr`, `Cbt` for `.cbt` and `Cb7` for `.cb7`, ignoring case. It raises `ValueError` for any other suffix. It filters image names, sorts them naturally and rejects an empty page list. It exposes `page_count`, checks bounds in `read_page(index)` and delegates reads and `close()` to the archive.
- `formats/archive.py` defines the internal `Archive` abstract base class with `entries()`, `read(entry)` and `close()`. Each immutable `ArchiveEntry` holds a name and an index into the archive's native members. Filtering and sorting change page positions while preserving these indices.
- `formats/cbz.py`, `formats/cbt.py` and `formats/cbr.py` implement `Archive` using `zipfile`, `tarfile` (uncompressed) and `rarfile`. Each opens and validates its archive, enumerates files and reads individual members on demand. Passing native objects to the library keeps duplicate ZIP and TAR names distinct. Each component closes its resources if initialization fails.
- `formats/cb7.py` retains the full py7zr file listing. Extraction selects by name, so duplicate regular-file names are rejected. Each read uses a fresh in-memory factory and resets the archive to release the buffer. The declared size is not a strict memory limit.
- `reader.py` (`Reader`): current page and navigation bounds, independent of GTK and archive implementation.

Native and Flatpak builds pin mstuttgart/rarfile at `cd7c666f8d600544587d7f612a4f81534b19fa7f` for the bsdtar argument order fix in [PR #160](https://github.com/markokr/rarfile/pull/160) and a fix that raises `BadRarFile` if a stored entry header disappears after indexing. Select bsdtar explicitly, enable strict parsing and CRC checks, and disable temporary archives for page reads. Compressed RAR3 comments can still cause rarfile to create and remove temporary archives during indexing. Delegate member lookup to rarfile. Duplicate names or a file and directory sharing a name can cause repeated pages or read failures. bsdtar interprets names as patterns, so CRC checks can detect mismatches but cannot guarantee exact member selection.

Use GDK/GTK for image decoding/display. Prefer composition and explicit ownership. Do not introduce a controller, generic provider interface, service layer, event bus, DI framework or plugin system before a concrete need is demonstrated. Revisit the comic contract when adding PDF.

## Proportionate quality
Handle malformed inputs and expected failures; avoid extracting untrusted archive paths. Read one page at a time, and release resources when replacing comics. Keep UI work responsive; a synchronous first prototype is acceptable only as an explicitly documented temporary limitation. Reassess robustness before stable release. Introduce resource limits, asynchronous loading or bounded caching only when justified by observed issues. No speculative performance targets or complex concurrency frameworks. Validate with representative comics.

Use focused unit tests for comic and navigation behavior, plus manual GUI checks. No new runtime or development dependency without approval. Keep installation working with Meson; validate Flatpak early. The PDF backend decision remains open.
