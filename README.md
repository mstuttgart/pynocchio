
<h1 align="center">
  <br>
  <a href="https://github.com/mstuttgart/pynocchio">
    <img src="./data/icons/hicolor/scalable/apps/io.github.mstuttgart.Gibi.svg" alt="Gibi Logo" width="20%"/>
  </a>
  <br>
  Gibi
  <br>
</h1>

<h4 align="center">A simple comic book reader</h4>

<p align="center">
  <a href="https://github.com/mstuttgart/pynocchio/actions?query=workflow%3A%22Github+CI%22">
    <img alt="GitHub Workflow Status" src="https://img.shields.io/github/actions/workflow/status/mstuttgart/pynocchio/ci.yml?color=a6bf2e&branch=develop">
  </a>
  <a style="text-decoration:none">
    <img src="https://img.shields.io/badge/GTK-4-blue?color=a6bf2e" alt="GTK 4"/>
  </a>
  <a href="https://github.com/mstuttgart/pynocchio/releases">
    <img alt="GitHub All Releases" src="https://img.shields.io/github/downloads/mstuttgart/pynocchio/total.svg?color=a6bf2e">
  </a>
  <a href="https://github.com/mstuttgart/pynocchio/blob/develop/LICENSE">
    <img alt="License" src="https://img.shields.io/github/license/mstuttgart/pynocchio.svg?color=a6bf2e">
  </a>
</p>

<p align="center">
  <a href="#features">Features</a> |
  <a href="#installation">Installation</a> |
  <a href="#contributing">Contributing</a> |
  <a href="#credits">Credits</a>
</p>

<p align="center">
  <img src="./.github/screenshot-01.png" alt="Pynocchio Comic Reader - Main Screen">
</p>

<p align="center">
  <em>The application screenshots contain pages of the webcomic <a href="https://www.peppercarrot.com/">Pepper&Carrot</a> by David Revoy, licensed under the <a href="https://creativecommons.org/licenses/by/4.0/">Creative Commons Attribution 4.0 International (CC BY 4.0)</a>.</em>
</p>

> [!IMPORTANT]
> This branch contains the ongoing development of Gibi 5.0, the successor to Pynocchio.
>
> The application is being rewritten using Python, GTK4 and libadwaita, with a focus on simplicity, maintainability, performance and native Linux desktop integration.
>
> This branch is currently experimental and is not ready for production use. For the stable version, please refer to the `main` branch and the existing releases.


The experimental reader opens CBZ (ZIP), CBT (uncompressed TAR), CBR (RAR3 and RAR5) and CB7 (7-Zip) comics.
It lists JPEG, PNG and WebP pages in natural filename order and reads each
page on demand without unpacking the comic to disk.

CB7 supports stored and non-solid compressed pages. Encrypted archives,
solid archives and duplicate file names are unsupported. Pages may fail
to load if py7zr changes their names during extraction.

CBR supports stored and individually compressed pages. Solid, encrypted and
password-protected archives are unsupported. Duplicate or conflicting member
names can cause repeated pages or read failures.
`bsdtar` treats compressed member names as patterns. Names such as `page[2].jpg`
can fail or select a different member. CRC checks caught the tested mismatch
but cannot guarantee exact member identity. For compressed RAR3 comments,
rarfile may create and remove temporary archives during indexing.

## Installation

Download latest release [here](https://github.com/mstuttgart/pynocchio/releases).


### Experimental local Flatpak

The Flatpak includes py7zr 1.1.4 and its eight runtime dependencies.
Flatpak Builder downloads checksum-pinned wheels before pip installs them
offline. The manifest provides native wheels for x86_64 and aarch64.
When updating the GNOME SDK or uv.lock, check both sets of wheels against
the runtime Python ABI (currently CPython 3.14).

Install Flatpak and flatpak-builder on the host and configure the Flathub
remote. The GNOME 51 Platform and matching SDK provide Python, PyGObject,
GTK 4, libadwaita and the Meson build tools. No host Python environment
or uv is needed for this build.

Gibi is a separate installation from previous Pynocchio and experimental
Nocchio versions. It does not import their settings or bookmarks, and it does
not remove their data. You may need to select Gibi as the default application
for comic files and grant portal access again.

From the repository root, install the runtime and SDK, then build and
install the current checkout for your user. The build replaces the contents
of the dedicated `flatpak-build/` directory.

```sh
flatpak install flathub org.gnome.Platform//51 org.gnome.Sdk//51
flatpak-builder --user --install --force-clean flatpak-build io.github.mstuttgart.Gibi.yml
flatpak run io.github.mstuttgart.Gibi
```

Use **Open** to select a CBZ, CBT, CBR or CB7 through the desktop portal. The sandbox has
no general access to your files or the network. Repeat the builder command
to test local changes. To remove the experimental app, run

```sh
flatpak uninstall --user io.github.mstuttgart.Gibi
```

For native development, install `bsdtar` (libarchive), GNU gettext and the GTK and AppStream gettext rules. Run `uv run --locked just setup` once, then
`uv run --locked just run`.

## Translations

Gibi follows the desktop locale and falls back to English. To preview
Brazilian Portuguese with the locale installed, close all Gibi windows
and run `LC_ALL=pt_BR.UTF-8 LANGUAGE=pt_BR uv run --locked just run`.

Keep English source strings in `_()` in Python and mark GTK labels with
`translatable="yes"`. List new source files in `po/POTFILES.in`. From the
repository root after setup, extract the template, merge changes into the
catalogs, review fuzzy and untranslated entries, then validate and build.

```sh
meson compile -C build gibi-pot
meson compile -C build gibi-update-po
msgfmt --check --statistics -o /dev/null po/pt_BR.po
msgcmp po/pt_BR.po po/gibi.pot
uv run --locked just build
```

To add a language, extract the template first. Run
`msginit --input=po/gibi.pot --locale=LOCALE --output-file=po/LOCALE.po`
with the locale code substituted for `LOCALE`. Add the code to `po/LINGUAS`,
translate the catalog, and run `meson setup --reconfigure build`. Repeat the
validation commands for the new language. Commit the PO file and language
list. Meson generates the template and compiled catalogs locally.

## Opening comics

Open one or more local CBZ, CBT, CBR or CB7 files with Gibi from your file
manager. Each file opens in a separate window, reusing empty windows first.
Flatpak forwards selected files through the document portal.

Use **New Window** (Ctrl+N) for an empty window. **Open** (Ctrl+O) replaces
the current comic only after the new first page loads. Ctrl+W closes the
current window and Ctrl+Q quits the application.

## Credits

Copyright (C) 2014-2025 by Michell Stuttgart
