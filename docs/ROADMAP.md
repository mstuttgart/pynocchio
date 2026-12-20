# Roadmap

Each delivery is a focused PR, reviewed and approved by the maintainer. Do not automatically begin the next delivery. No fixed dates or feature-parity requirement.

1. **CBZ reader:** existing GTK window opens a local CBZ, displays the first page, navigates with bounds, preserves aspect ratio and handles expected failures. Unit tests cover indexing, ordering and navigation. Existing checks and build pass. Document temporary synchronous loading limitations.
2. **Experimental Flatpak:** install and launch in the sandbox; open a local document through the chooser; verify resources and permissions. No public publication yet.
3. **CBT reader:** open uncompressed TAR comics with the standard library. Share CBZ ordering, filtering, on-demand reads and navigation. Verify failed reads and document replacement.
4. **CBR reader:** read non-solid, unencrypted RAR3 and RAR5 comics with rarfile and bsdtar. Revisit the temporary fork after upstream PR #160.
   - **4.2 (current)** Separate archive operations from comic page indexing and reading while preserving CBZ, CBT and CBR behavior.
5. **CB7 reader:** evaluate a 7-Zip backend and add a separate `Cb7` implementation of `Archive` in a future delivery.
6. **PDF reader:** evaluate and deliver PDF support separately.
7. **Reading experience and desktop integration:** fit modes, page selector, fullscreen, shortcuts, MIME, file-manager opening and translations. Keep the interface minimal.
8. **Stable 5.0 release:** reassess robustness and memory use with representative CBZ, CBT, CBR, CB7 and PDF files. Defer resource limits, asynchronous loading and caching until justified. Verify regressions, installation, updates and documentation. Flathub publication requires maintainer approval.

Future features include reading ComicInfo.xml and MetronInfo.xml metadata. See FEATURES.md for other candidates. Revisit priorities after each release.
