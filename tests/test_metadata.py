"""Check the desktop and About metadata without a display or a configured build."""

import tomllib
from configparser import ConfigParser
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def test_desktop_and_about_metadata_agree() -> None:
    data = ROOT / "data"
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    metadata = ElementTree.parse(data / "io.github.mstuttgart.Gibi.metainfo.xml.in")
    app_id = metadata.findtext("id")

    assert app_id == "io.github.mstuttgart.Gibi"
    assert metadata.findtext("launchable") == f"{app_id}.desktop"
    assert metadata.findtext("project_license") == project["license"]
    assert metadata.findtext("developer/name") == project["authors"][0]["name"]

    desktop = ConfigParser(interpolation=None)
    desktop.read(data / f"{app_id}.desktop")
    entry = desktop["Desktop Entry"]

    assert entry["Name"] == metadata.findtext("name") == "Gibi"
    assert entry["Comment"] == metadata.findtext("summary")
    assert entry["Exec"] == f"{project['name']} %F"
    assert set(entry["MimeType"].rstrip(";").split(";")) == {
        "application/vnd.comicbook+zip",
        "application/x-cbz",
        "application/x-cbt",
        "application/vnd.comicbook-rar",
        "application/x-cbr",
        "application/x-cb7",
    }
    assert entry["Icon"] == app_id
    assert (data / "icons/hicolor/scalable/apps" / f"{app_id}.svg").is_file()
    assert (data / "icons/hicolor/symbolic/apps" / f"{app_id}-symbolic.svg").is_file()
