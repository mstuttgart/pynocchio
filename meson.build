project(
    'nocchio',
    version: '5.0.0.dev0',
    meson_version: '>= 1.0.0',
)

application_name = 'Nocchio'
application_id = 'io.github.mstuttgart.Nocchio'


message(meson.project_name())
message(meson.project_version())

python = import('python')
gnome = import('gnome')

py = python.find_installation('python3')

message(py.get_install_dir())

py.install_sources(
    [
        'src/nocchio/__init__.py',
        'src/nocchio/__main__.py',
        'src/nocchio/application.py',
        'src/nocchio/document.py',
        'src/nocchio/reader.py',
        'src/nocchio/window.py',
    ],
    subdir: 'nocchio',
)

conf = configuration_data()

resource_file = get_option('prefix') / get_option('datadir') / 'nocchio' / 'nocchio.gresource'

conf.set('PYTHON', py.full_path())
conf.set('MODULE_NAME', meson.project_name())
conf.set('RESOURCE_FILE', resource_file)

configure_file(
    input: 'data/nocchio.in',
    output: 'nocchio',
    configuration: conf,
    install: true,
    install_dir: get_option('bindir'),
    install_mode: 'rwxr-xr-x',
)

gnome.compile_resources(
    'nocchio',
    'data/nocchio.gresource.xml',
    source_dir: 'data',
    gresource_bundle: true,
    install: true,
    install_dir: get_option('datadir') / 'nocchio',
)


