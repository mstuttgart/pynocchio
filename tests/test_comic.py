import zlib
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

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


def test_rejects_unsupported_extension(tmp_path: Path) -> None:
    path = tmp_path / "book.zip"

    with ZipFile(path, "w") as archive:
        archive.writestr("1.png", b"page")

    with pytest.raises(ValueError, match="Unsupported comic extension"):
        Comic(path)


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


def test_duplicate_zip_names_after_filtering_and_sorting(tmp_path: Path) -> None:
    path = tmp_path / "duplicates.cbz"

    with ZipFile(path, "w") as archive:
        archive.writestr("10.png", b"last")
        archive.writestr("notes.txt", b"ignore")
        archive.writestr("2.png", b"first")

        with pytest.warns(UserWarning, match="Duplicate name"):
            archive.writestr("2.png", b"second")

    with closing(Comic(path)) as comic:
        assert comic.read_page(1) == b"second"
        assert comic.read_page(0) == b"first"
        assert comic.read_page(2) == b"last"


def test_corrupt_deflate_stream(tmp_path: Path) -> None:
    path = tmp_path / "corrupt.cbz"

    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("1.png", b"page")

    data = bytearray(path.read_bytes())
    # Set the first DEFLATE block type to the reserved value 3.
    data[30 + len("1.png")] |= 0b110
    path.write_bytes(data)

    with closing(Comic(path)) as comic, pytest.raises(BadZipFile) as failure:
        comic.read_page(0)

    assert isinstance(failure.value.__cause__, zlib.error)


def test_unsupported_zip_compression(tmp_path: Path) -> None:
    path = tmp_path / "unsupported.cbz"

    with ZipFile(path, "w") as archive:
        archive.writestr("1.png", b"page")

    data = bytearray(path.read_bytes())
    # Compression method in the local header and central directory.
    data[8] = data[data.index(b"PK\x01\x02") + 10] = 255
    path.write_bytes(data)

    with closing(Comic(path)) as comic, pytest.raises(BadZipFile) as failure:
        comic.read_page(0)

    assert isinstance(failure.value.__cause__, NotImplementedError)


def test_encrypted_zip_member(tmp_path: Path) -> None:
    path = tmp_path / "encrypted.cbz"

    with ZipFile(path, "w") as archive:
        archive.writestr("2.png", b"private")
        archive.writestr("1.png", b"public")

    data = bytearray(path.read_bytes())
    # Encryption flag of the first physical member in both headers.
    data[6] |= 1
    data[data.index(b"PK\x01\x02") + 8] |= 1
    path.write_bytes(data)

    with closing(Comic(path)) as comic:
        assert comic.read_page(0) == b"public"

        with pytest.raises(BadZipFile, match="Encrypted"):
            comic.read_page(1)
