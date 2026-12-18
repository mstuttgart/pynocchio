# Architecture

Use the existing Python 3.12+ / GTK4 / libadwaita / PyGObject stack, GtkBuilder, GResource and Meson. uv and Just support development. Keep the source layout flat until growth justifies packages.

## Initial responsibilities
- `application.py`: application lifecycle and global actions.
- `window.py`: window, actions, file selection, rendering and simple coordination.
- `document.py` (proposed): CBZ indexing and on-demand page bytes using `zipfile`. No GTK dependency. Explicit resource lifetime and natural ordering.
- `reader.py` (proposed): current page and navigation bounds, independent of GTK and archive implementation.

Use GDK/GTK for image decoding/display. Prefer composition and explicit ownership. Do not introduce a controller, generic provider interface, service layer, event bus, DI framework or plugin system before a concrete need is demonstrated. Revisit the document contract when adding CBR/PDF.

## Proportionate quality
Handle malformed inputs and expected failures; avoid extracting untrusted archive paths. Read one page at a time, consider practical size limits, and release resources when replacing documents. Keep UI work responsive; a synchronous first prototype is acceptable only as an explicitly documented temporary limitation. Add controlled background work and bounded caching when needed, before stable release. No speculative performance targets or complex concurrency frameworks. Validate with representative documents.

Use focused unit tests for document and navigation behavior, plus manual GUI checks. No new runtime or development dependency without approval. Keep installation working with Meson; validate Flatpak early. PDF and CBR backend decisions remain open.
