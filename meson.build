project(
    'nocchio',
    'c',
    version: '5.0.0.dev0',
    default_options: [
        'c_std=c17',
        'warning_level=3',
    ],
)

gtk_dep = dependency('gtk4')
adw_dep = dependency('libadwaita-1')
archive_dep = dependency('libarchive')

sources = files(
    'src/main.c',
    'src/window.c',
    'src/comic.c',
)

executable(
    'nocchio',
    sources,
    dependencies: [
        gtk_dep,
        adw_dep,
        archive_dep,
    ],
    install: true,
)
