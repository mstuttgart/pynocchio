project(
    'gibi',
    version: '5.0.0.dev0',
    meson_version: '>= 1.0.0',
)

application_id = 'io.github.mstuttgart.Gibi'


message(meson.project_name())
message(meson.project_version())

python = import('python')
gnome = import('gnome')
i18n = import('i18n')
subdir('po')

py = python.find_installation('python3')

message(py.get_install_dir())

py.install_sources(
    [
        'src/gibi/__init__.py',
        'src/gibi/__main__.py',
        'src/gibi/application.py',
        'src/gibi/comic.py',
        'src/gibi/i18n.py',
        'src/gibi/reader.py',
        'src/gibi/window.py',
    ],
    subdir: 'gibi',
)

py.install_sources(
    [
        'src/gibi/formats/__init__.py',
        'src/gibi/formats/archive.py',
        'src/gibi/formats/cbz.py',
        'src/gibi/formats/cbt.py',
        'src/gibi/formats/cb7.py',
        'src/gibi/formats/cbr.py',
    ],
    subdir: 'gibi/formats',
)

conf = configuration_data()

resource_file = get_option('prefix') / get_option('datadir') / 'gibi' / 'gibi.gresource'

conf.set('PYTHON', py.full_path())
conf.set('MODULE_NAME', meson.project_name())
conf.set('LOCALEDIR', get_option('prefix') / get_option('localedir'))
conf.set('RESOURCE_FILE', resource_file)

configure_file(
    input: 'data/gibi.in',
    output: 'gibi',
    configuration: conf,
    install: true,
    install_dir: get_option('bindir'),
    install_mode: 'rwxr-xr-x',
)

datadir = get_option('datadir')
i18n.merge_file(
    type: 'desktop',
    input: 'data/' + application_id + '.desktop',
    output: application_id + '.desktop',
    po_dir: 'po',
    install: true,
    install_dir: datadir / 'applications',
)

icon_dir = 'icons/hicolor/scalable/apps'
install_data('data' / icon_dir / (application_id + '.svg'), install_dir: datadir / icon_dir)
symbolic_dir = 'icons/hicolor/symbolic/apps'
install_data('data' / symbolic_dir / (application_id + '-symbolic.svg'), install_dir: datadir / symbolic_dir)
install_data('LICENSE', install_dir: datadir / 'licenses' / application_id)

metainfo_source = configure_file(
    input: 'data/' + application_id + '.metainfo.xml.in',
    output: application_id + '.metainfo.xml.in',
    configuration: {'VERSION': meson.project_version()},
)

metainfo = i18n.merge_file(
    input: metainfo_source,
    output: application_id + '.metainfo.xml',
    po_dir: 'po',
    install: true,
    install_dir: datadir / 'metainfo',
)

gnome.compile_resources(
    'gibi',
    'data/gibi.gresource.xml',
    source_dir: 'data',
    dependencies: metainfo,
    gresource_bundle: true,
    install: true,
    install_dir: get_option('datadir') / 'gibi',
)


