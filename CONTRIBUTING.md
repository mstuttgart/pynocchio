# Contributing to Gibi

Start with the [reading guide](docs/FEATURES.md), [architecture](docs/ARCHITECTURE.md)
and [roadmap](docs/ROADMAP.md). Run commands from the repository root.

## Native development

Install the following on Linux.

- Python 3.12 or later and uv. The locked development environment includes Just.
- GTK 4.20 and libadwaita 1.8 or later, with their GObject introspection data.
- A C compiler, pkg-config, Python headers, Cairo and GIRepository 2.0
  development files for building the Python bindings.
- Meson 1.0 or later, Ninja, GLib resource tools, GNU gettext and the GTK
  and AppStream gettext rules.
- `bsdtar` from libarchive for CBR support and tests.

Python 3.12 is the declared minimum. The stable GTK and libadwaita minimums
are inferred from the APIs and library dependencies. Gibi uses GtkFileDialog
(GTK 4.10) and AdwShortcutsDialog (libadwaita 1.8). Libadwaita 1.8 requires
GTK 4.19.4 or later, making 4.20 the first suitable stable GTK release.
The minimum combination has not been verified together.

PyGObject is required without a declared minimum. `uv.lock` selects 3.58.1.
The automated suite, including GTK navigation tests, passed with Python
3.13.18, PyGObject 3.58.1, GTK 4.24 and libadwaita 1.10 during 5.0 development.

If you renamed the checkout from pynocchio to gibi, move any old
`.venv/` and `build/` directories aside before setup. Both can contain
absolute paths to the previous checkout.

Configure once, then build and launch from the checkout. The first uv run
sets up the environment. The run recipe also builds changed resources.

```sh
uv run --locked just setup
uv run --locked just build
uv run --locked just run
```

## Checks and tests

Run `uv run --locked just check` before submitting. It runs the following
checks and verifies the lockfile.

```sh
uv run --locked just lint
uv run --locked just format-check
uv run --locked just typecheck
uv run --locked just test
```

Use `uv run --locked just format` to apply Ruff fixes and formatting.
Review the resulting diff. Type checking uses mypy on src and tests.

Build first and run in a graphical session for the GTK navigation tests.
They skip without `build/gibi.gresource` or an available GTK display.
Check pytest's skip count. Exercise affected interactions manually and
report those results separately.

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

## Flatpak development builds

Install Flatpak and flatpak-builder on the host and configure the Flathub
remote. The GNOME 51 Platform and matching SDK provide Python, PyGObject,
GTK 4, libadwaita and the Meson build tools. No host Python environment
or uv is needed for this build.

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

The manifest pins Python dependencies and includes architecture-specific
wheels for x86_64 and aarch64. When updating the SDK or Python dependencies,
check both sets against the runtime Python ABI (currently CPython 3.14).

## Submitting changes

1. Check [existing issues](https://github.com/mstuttgart/gibi/issues).
   Discuss scope, new dependencies and changes to behavior or architecture
   with the maintainer first.
2. Create a focused branch from `develop`. Keep reading logic independent
   of GTK. Include regression tests where relevant and update Meson when
   adding installed modules.
3. Run the checks above. Rebuild after resource or build changes.
4. Use an imperative commit subject with a component prefix, such as
   `docs: Explain local Flatpak builds`. Open a pull request against
   `develop` describing the purpose, design decisions, dependencies,
   validation, remaining manual checks and limitations. Wait for maintainer review.

Refer to the [GNOME Human Interface Guidelines](https://developer.gnome.org/hig/),
[accessibility checklist](https://developer.gnome.org/hig/guidelines/accessibility.html)
and [programming guidelines](https://developer.gnome.org/documentation/guidelines/programming.html).
