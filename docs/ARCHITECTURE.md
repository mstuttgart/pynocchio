# Architecture

Gibi uses Python and PyGObject. Meson installs the modules under
`src/gibi` and bundles the GtkBuilder template, CSS, icons and translated
AppStream metadata in a GResource. The launcher supplies resource and
locale paths. `__main__.py` loads translations and registers the resource
before importing the application and its window template.

## Ownership and data flow

- `application.py` handles activation, global actions and external files.
  It reuses empty windows and releases resources when a window is removed.
- `window.py` owns each window's comic, reader, texture, scroll position,
  fitting mode and fullscreen state. Both the chooser and external opens
  use the same loading path.
- `reader.py` tracks page position and navigation bounds independently
  of GTK and the archive format.
- `comic.py` selects an archive by extension, filters and naturally sorts
  image names, rejects empty results and checks page indices before reads.
- `formats/archive.py` defines the internal Archive interface. Each entry
  retains its native member index through filtering and sorting. ZIP and
  TAR reads use native member objects to distinguish duplicate names.
- The format modules use zipfile, tarfile, rarfile and py7zr. CB7 extraction
  selects by name, so duplicate file names are rejected. Each read uses
  a fresh in-memory factory and resets the archive to release the buffer.
  The declared size is not a strict memory limit.

## RAR compatibility

Native and Flatpak builds pin mstuttgart/rarfile at
`cd7c666f8d600544587d7f612a4f81534b19fa7f` for the bsdtar argument order
fix in [PR #160](https://github.com/markokr/rarfile/pull/160) and a fix
that raises BadRarFile if a stored entry header disappears after indexing.

The backend selects bsdtar, enables strict parsing and CRC checks, and
disables temporary archives for page reads. Compressed RAR3 comments can
still cause temporary archives during indexing. CRC checks cannot guarantee
exact member selection because bsdtar interprets names as patterns.

## Page loading

The window asks Comic for one page and decodes the bytes into a GDK
texture. It commits a replacement only after displaying the first page,
then closes the previous comic. A failed page read leaves the reader
position unchanged.

Indexing, reading and decoding run synchronously on the GTK thread.
There is no page cache. The archive backends read into memory without
extracting a directory tree. See the [roadmap](ROADMAP.md) for release
validation and [CONTRIBUTING.md](../CONTRIBUTING.md) for build instructions.
