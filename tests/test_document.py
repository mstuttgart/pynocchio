from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

import pytest

from nocchio.document import Document


def test_index_and_read_on_demand(tmp_path: Path) -> None:
    path = tmp_path / "book.cbz"
    with ZipFile(path, "w") as archive:
        archive.writestr("chapter10/1.webp", b"third")
        archive.writestr("Chapter2/10.JPG", b"second")
        archive.writestr("chapter2/2.png", b"first")
        archive.writestr("notes.txt", b"ignore")
        archive.writestr("folder.jpeg/", b"")
    with (
        patch.object(ZipFile, "read", autospec=True, side_effect=ZipFile.read) as read,
        closing(Document(path)) as document,
    ):
        assert document.page_count == 3
        read.assert_not_called()
        assert document.read_page(1) == b"second"
        read.assert_called_once()
        assert document.read_page(0) == b"first"
        assert document.read_page(2) == b"third"
        for index in (-1, 3):
            with pytest.raises(IndexError):
                document.read_page(index)
    with pytest.raises(ValueError):
        document.read_page(0)


def test_invalid_and_empty_archives(tmp_path: Path) -> None:
    path = tmp_path / "bad.cbz"
    path.write_bytes(b"invalid")
    with pytest.raises(BadZipFile):
        Document(path)
    with ZipFile(path, "w") as archive:
        archive.writestr("notes.txt", b"")
    with pytest.raises(ValueError, match="No supported images"):
        Document(path)
