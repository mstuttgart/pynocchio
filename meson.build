project(
    'pynocchio',
    'c',
    version: '5.0.0.dev0',
    default_options: [
        'c_std=c17',
        'warning_level=3',
    ],
)

gtk_dep = dependency('gtk4')
adw_dep = dependency('libadwaita-1')

sources = files(
    'src/main.c',
    'src/window.c',
)

executable(
    'pynocchio',
    sources,
    dependencies: [
        gtk_dep,
        adw_dep,
    ],
    install: true,
)
