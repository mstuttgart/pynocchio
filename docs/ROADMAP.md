# Roadmap

Gibi is a GTK 4 rewrite of Pynocchio. The earlier Qt versions provide
behavioral references. Each delivery is reviewed separately by the
maintainer. There is no fixed release date.

## 5.0 preparation

The archive readers, experimental local Flatpak, reading controls,
desktop file opening and translations are in place. See [NEWS](../NEWS)
for the unreleased changes and [Features](FEATURES.md) for current limits.

- **7.4.3 — Documentation and maintenance.** Keep installation, contribution
  guidance and release notes aligned with the project.
- **7.4.4 — Interface and accessibility.** Check fullscreen controls,
  keyboard focus, screen reader feedback, contrast and adaptive layouts.
  Small windows are a design goal without a mobile support commitment.
- **7.5 — Final Flatpak review.** Verify runtime dependencies, permissions,
  metadata, screenshots and installation. Flathub publication requires
  separate maintainer approval.
- **7.6 — Release candidate validation.** Check regressions, updates and
  migration guidance. Assess responsiveness and memory use with representative
  comics before deciding on resource limits, asynchronous loading or caching.

## Pending interface checks on GNOME

Orca, physical touch (including hybrid input) and virtual keyboard testing
are not required for the 5.0 release.

- Check what Orca reads in English and Brazilian Portuguese. Use the results
  to decide whether page context or page change announcements need work.
- Test a physical touchscreen and switching between touch and a pointer.
  Check page selection with the virtual keyboard open.
- Check enlarged text with typical comic page counts. In virtual tests,
  five-digit counters pushed the minimum window width above 360 pixels.
- Verify selection and cancellation in the external file chooser on very
  small displays. Its frame exceeded the 360 × 294 test display, but whether
  users could reach all controls remains unverified.

## Open decisions

PDF support was proposed separately. Its backend and release timing
remain open. Revisit the [rarfile fork](ARCHITECTURE.md#rar-compatibility)
when the upstream fixes are available.

Earlier ideas include recent files, reading progress, bookmarks, additional
page layouts, zoom, thumbnails, rotation, image directories, adjacent
documents, export and ComicInfo.xml or MetronInfo.xml metadata. These are
candidates without a delivery commitment.
