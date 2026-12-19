import zipfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_LZMA, BadZipFile, ZipFile

import pytest

from pynocchio.comic import Comic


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
        closing(Comic(path)) as comic,
    ):
        assert comic.page_count == 3
        read.assert_not_called()

        assert comic.read_page(1) == b"second"
        read.assert_called_once()

        assert comic.read_page(0) == b"first"
        assert comic.read_page(2) == b"third"

        for index in (-1, 3):
            with pytest.raises(IndexError):
                comic.read_page(index)

    with pytest.raises(ValueError):
        comic.read_page(0)


def test_invalid_and_empty_archives(tmp_path: Path) -> None:
    path = tmp_path / "bad.cbz"
    path.write_bytes(b"invalid")

    with pytest.raises(BadZipFile):
        Comic(path)

    with ZipFile(path, "w") as archive:
        archive.writestr("notes.txt", b"")

    with pytest.raises(ValueError, match="No supported images"):
        Comic(path)


def test_unsupported_zip_version(tmp_path: Path) -> None:
    path = tmp_path / "unsupported.cbz"

    with ZipFile(path, "w") as archive:
        archive.writestr("1.png", b"page")

    data = bytearray(path.read_bytes())
    # Version needed to extract, in the central directory.
    data[data.index(b"PK\x01\x02") + 6] = 255
    path.write_bytes(data)

    with pytest.raises(BadZipFile):
        Comic(path)


@pytest.mark.parametrize(
    ("method", "offset"),
    [(ZIP_LZMA, 4)] + ([(zipfile.ZIP_ZSTANDARD, 0)] if hasattr(zipfile, "ZIP_ZSTANDARD") else []),
)
def test_corrupt_compressed_page(tmp_path: Path, method: int, offset: int) -> None:
    path = tmp_path / "corrupt.cbz"

    with ZipFile(path, "w", compression=method) as archive:
        archive.writestr("1.png", b"page")
        archive.writestr("2.png", b"good")

    data = bytearray(path.read_bytes())
    # Corrupt the LZMA properties or the Zstandard frame signature.
    data[data.index(b"1.png") + len(b"1.png") + offset] = 255
    path.write_bytes(data)

    with closing(Comic(path)) as comic:
        with pytest.raises(BadZipFile):
            comic.read_page(0)

        assert comic.read_page(1) == b"good"
