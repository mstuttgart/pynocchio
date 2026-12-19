# Product scope

The GTK4 rewrite of Pynocchio preserves the original logo, license, history and contributor credits. It is a small Linux comic reader with a minimal interface and accessible controls. Official distribution targets Flatpak and Flathub. The PyQt5 and PySide6 versions are behavioral references, not architectural templates. Start with fresh user data; no legacy data migration.

## First delivery
- Open a local CBZ, list supported image entries in natural order, display the first page and navigate forward/backward.
- Preserve aspect ratio and handle cancellation, empty archives, invalid files and page boundaries. Preserve the current document when opening another fails.
- Read only requested page data; do not extract an archive to disk.

## Proposed stable 5.0 scope
CBZ, CBR and PDF; single-page reading; fit width/height/window; page selection, keyboard navigation and fullscreen; responsive reading and bounded resource use; desktop file opening, MIME integration, system appearance, translations and Flatpak distribution. Validate exact scope before release; CBR/PDF backends are not yet selected.

## Later
Recent files, reading progress, bookmarks, double-page and manga modes, manual zoom, thumbnails, CBT/CB7, rotation, image directories, adjacent documents, continuous reading and export. These are candidates, not commitments. No database until a feature needs it.

The initial reader indexes JPEG, PNG and WebP filenames. Archive indexing, page reads and image decoding temporarily run synchronously on the GTK thread. Large or highly compressed pages may pause the interface and consume substantial memory. Only the requested page is read, with no page cache.
