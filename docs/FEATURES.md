# Product scope

The GTK4 rewrite of Pynocchio preserves the original logo, license, history and contributor credits. It is a small Linux comic reader with a minimal interface and accessible controls. Official distribution targets Flatpak and Flathub. The PyQt5 and PySide6 versions are behavioral references, not architectural templates. Start with fresh user data; no legacy data migration.

## Current delivery: CB7
- Open a local CBZ (ZIP), CBT (uncompressed TAR), CBR (RAR3 and RAR5) or CB7 (7-Zip), list supported image entries in natural order, display the first page and navigate forward/backward.
- Preserve aspect ratio and handle cancellation, empty archives, invalid files and page boundaries. Keep the current comic and page visible if opening or reading fails.
- Read only requested page data; do not extract an archive to disk.
- CBR supports stored and individually compressed pages. Reject solid, encrypted and password-protected archives. Duplicate or conflicting member names can cause repeated pages or read failures. Pattern characters in compressed names may cause failed or incorrect selection even with integrity checks enabled.
- CB7 supports stored and non-solid compressed pages with unique regular-file names. Reject encrypted and password-protected archives. A page can fail to load if py7zr sanitizes its name.

## Proposed stable 5.0 scope
CBZ, CBT, CBR, CB7 and PDF; single-page reading; fit width/height/window; page selection, keyboard navigation and fullscreen; responsive reading and bounded resource use; desktop file opening, MIME integration, system appearance, translations and Flatpak distribution. Validate exact scope before release. PDF backend selection remains open.

## Later
Recent files, reading progress, bookmarks, double-page and manga modes, manual zoom, thumbnails, reading metadata from `ComicInfo.xml` and `MetronInfo.xml`, rotation, image directories, adjacent documents, continuous reading and export. These are candidates, not commitments. No database until a feature needs it.

## Reading performance

The reader indexes JPEG, PNG and WebP filenames. Archive indexing, page reads and image decoding temporarily run synchronously on the GTK thread. Large or highly compressed pages may pause the interface and consume substantial memory. Only the requested page is read, with no page cache. Reassess robustness before stable release. Defer resource limits, asynchronous loading and caching until representative tests justify them.
