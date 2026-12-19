"""Check the desktop and About metadata without a display or a configured build."""

import tomllib
from configparser import ConfigParser
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def test_desktop_and_about_metadata_agree() -> None:
    data = ROOT / "data"
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    metadata = ElementTree.parse(data / "io.github.mstuttgart.Pynocchio.metainfo.xml.in")
    app_id = metadata.findtext("id")

    assert app_id == "io.github.mstuttgart.Pynocchio"
    assert metadata.findtext("launchable") == f"{app_id}.desktop"
    assert metadata.findtext("project_license") == project["license"]
    assert metadata.findtext("developer/name") == project["authors"][0]["name"]

    desktop = ConfigParser()
    desktop.read(data / f"{app_id}.desktop")
    entry = desktop["Desktop Entry"]

    assert entry["Name"] == metadata.findtext("name") == "Pynocchio"
    assert entry["Exec"] == project["name"] == "pynocchio"
    assert entry["Icon"] == app_id
    assert (data / "icons/hicolor/scalable/apps" / f"{app_id}.svg").is_file()
