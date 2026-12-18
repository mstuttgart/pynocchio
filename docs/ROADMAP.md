# Roadmap

Each delivery is a focused PR, reviewed and approved by the maintainer. Do not automatically begin the next delivery. No fixed dates or feature-parity requirement.

1. **CBZ reader:** existing GTK window opens a local CBZ, displays the first page, navigates with bounds, preserves aspect ratio and handles expected failures. Unit tests cover indexing, ordering and navigation. Existing checks and build pass. Document temporary synchronous loading limitations.
2. **Experimental Flatpak:** install and launch in the sandbox; open a local document through the chooser; verify resources and permissions. No public publication yet.
3. **Reading robustness:** address observed responsiveness and memory issues, controlled background loading/cancellation where needed, practical input limits and bounded caching if justified. Test document replacement and failure paths.
4. **CBR and PDF:** evaluate backends and packaging first; implement separately after approval. Reuse reading behavior without unnecessary abstraction.
5. **Reading experience and desktop integration:** fit modes, page selector, fullscreen, shortcuts, MIME, file-manager opening and translations. Keep the interface minimal.
6. **Stable release:** representative manual reading tests, focused regressions, installation/update validation, documentation and Flathub submission. Publication requires maintainer approval.

Later features are listed in FEATURES.md. Revisit priorities after each release.
