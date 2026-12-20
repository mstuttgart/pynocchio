from contextlib import closing
from lzma import LZMAError
from pathlib import Path
from unittest.mock import patch

import pytest
from py7zr import FILTER_COPY, FILTER_LZMA2, SevenZipFile
from py7zr.exceptions import ArchiveError, CrcError, PasswordRequired
from py7zr.io import BytesIOFactory

from pynocchio.comic import Comic


@pytest.mark.parametrize("method", [FILTER_COPY, FILTER_LZMA2])
def test_selective_reads(tmp_path: Path, method: int) -> None:
    path = tmp_path / "book.Cb7"

    # Append to create independent compression blocks.
    with SevenZipFile(path, "w", filters=[{"id": method}]) as archive:
        archive.writestr(b"last", "chapter/10.JPG")

    with SevenZipFile(path, "a", filters=[{"id": method}]) as archive:
        archive.writestr(b"first", "chapter/2.png")

    with SevenZipFile(path, "a") as archive:
        archive.writestr(b"ignore", "notes.txt")

    with (
        patch.object(
            SevenZipFile, "extract", autospec=True, side_effect=SevenZipFile.extract
        ) as extract,
        closing(Comic(path)) as comic,
    ):
        assert comic.page_count == 2
        extract.assert_not_called()

        assert comic.read_page(0) == b"first"
        assert extract.call_args.kwargs["targets"] == ["chapter/2.png"]
        assert comic.read_page(1) == b"last"
        assert comic.read_page(0) == b"first"
        assert comic.read_page(0) == b"first"


def test_rejects_solid_and_duplicate_names(tmp_path: Path) -> None:
    path = tmp_path / "book.cb7"

    with SevenZipFile(path, "w") as archive:
        archive.writestr(b"first", "1.jpg")
        archive.writestr(b"last", "2.jpg")

    with pytest.raises(ValueError, match="solid"):
        Comic(path)

    with SevenZipFile(path, "w") as archive:
        archive.writestr(b"first", "1.jpg")

    with SevenZipFile(path, "a") as archive:
        archive.writestr(b"other", "1.jpg")

    with pytest.raises(ValueError, match="Duplicate"):
        Comic(path)


@pytest.mark.parametrize("header", [False, True])
def test_rejects_encryption(tmp_path: Path, header: bool) -> None:
    path = tmp_path / "encrypted.cb7"

    with SevenZipFile(path, "w", password="test", header_encryption=header) as archive:
        archive.writestr(b"page", "1.jpg")

    with pytest.raises(PasswordRequired if header else ValueError):
        Comic(path)


def test_failed_reads(tmp_path: Path) -> None:
    path = tmp_path / "book.cb7"

    with SevenZipFile(path, "w") as archive:
        archive.writestr(b"page", "1.jpg")

    with closing(Comic(path)) as comic:
        with (
            patch.object(BytesIOFactory, "get", side_effect=KeyError),
            pytest.raises(ValueError, match="page name"),
        ):
            comic.read_page(0)

        assert comic.read_page(0) == b"page"

        with (
            patch.object(SevenZipFile, "extract", side_effect=CrcError(1, 2, "1.jpg")),
            patch.object(SevenZipFile, "reset", side_effect=OSError),
            pytest.raises(CrcError),
        ):
            comic.read_page(0)


@pytest.mark.parametrize("control, cause", [(b"\x00", EOFError), (b"\x03", LZMAError)])
def test_corrupt_lzma2_page(tmp_path: Path, control: bytes, cause: type[Exception]) -> None:
    path = tmp_path / "book.cb7"

    with SevenZipFile(path, "w", filters=[{"id": FILTER_LZMA2}]) as archive:
        archive.writestr(b"page", "1.jpg")

    # After the 32-byte 7z header, force an early end or an invalid LZMA2 control byte.
    with path.open("r+b") as stream:
        stream.seek(32)
        stream.write(control)

    with closing(Comic(path)) as comic:
        with pytest.raises(ArchiveError) as failure:
            comic.read_page(0)

        assert isinstance(failure.value.__cause__, cause)
