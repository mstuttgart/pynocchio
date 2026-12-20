import tarfile
from contextlib import closing
from io import BytesIO
from pathlib import Path
from tarfile import TarFile, TarInfo
from unittest.mock import patch

import pytest

from pynocchio.comic import Comic


def _add(archive: TarFile, name: str, data: bytes) -> None:
    entry = TarInfo(name)
    entry.size = len(data)

    archive.addfile(entry, BytesIO(data))


def test_index_and_read_cbt_on_demand(tmp_path: Path) -> None:
    path = tmp_path / "book.CBT"

    with TarFile.open(path, "w") as archive:
        _add(archive, "chapter10/1.webp", b"fourth")
        _add(archive, "Chapter2/10.JPG", b"third")
        _add(archive, "chapter2/2.png", b"first")
        _add(archive, "chapter2/3.png", b"second")
        _add(archive, "cover.jpeg", b"last")
        _add(archive, "notes.txt", b"ignore")

        for kind in (tarfile.DIRTYPE, tarfile.SYMTYPE):
            entry = TarInfo("ignore.jpg")
            entry.type = kind
            entry.linkname = "cover.jpeg"
            archive.addfile(entry)

    with (
        patch.object(
            TarFile, "extractfile", autospec=True, side_effect=TarFile.extractfile
        ) as read,
        closing(Comic(path)) as comic,
    ):
        assert comic.page_count == 5

        for index in (-1, 5):
            with pytest.raises(IndexError):
                comic.read_page(index)

        read.assert_not_called()
        assert comic.read_page(2) == b"third"
        read.assert_called_once()

        assert comic.read_page(0) == b"first"
        assert comic.read_page(1) == b"second"
        assert comic.read_page(3) == b"fourth"
        assert comic.read_page(4) == b"last"

    with pytest.raises(OSError):
        comic.read_page(0)


def test_invalid_and_compressed_cbt(tmp_path: Path) -> None:
    path = tmp_path / "bad.cbt"
    path.write_bytes(b"invalid")

    with pytest.raises(tarfile.ReadError):
        Comic(path)

    with TarFile.open(path, "w:gz") as archive:
        _add(archive, "1.png", b"page")

    with pytest.raises(tarfile.ReadError):
        Comic(path)


def test_empty_cbt_closes_archive(tmp_path: Path) -> None:
    path = tmp_path / "empty.cbt"

    with TarFile.open(path, "w"):
        pass

    archive = TarFile.open(path)

    with (
        patch.object(TarFile, "open", return_value=archive),
        pytest.raises(ValueError, match="No supported images"),
    ):
        Comic(path)

    with pytest.raises(OSError):
        archive.getmembers()


def test_truncated_page_keeps_other_pages_readable(tmp_path: Path) -> None:
    path = tmp_path / "truncated.cbt"

    with TarFile.open(path, "w") as archive:
        _add(archive, "1.png", b"good")
        # Make the page larger than the file buffer used while indexing headers.
        _add(archive, "2.png", bytes(2 * 1024 * 1024))

    with closing(Comic(path)) as comic:
        with path.open("r+b") as file:
            file.truncate(32768)

        with pytest.raises(tarfile.ReadError):
            comic.read_page(1)

        assert comic.read_page(0) == b"good"


def test_duplicate_tar_names_after_filtering_and_sorting(tmp_path: Path) -> None:
    path = tmp_path / "duplicates.cbt"

    with TarFile.open(path, "w") as archive:
        _add(archive, "10.png", b"last")
        _add(archive, "notes.txt", b"ignore")
        _add(archive, "2.png", b"first")
        _add(archive, "2.png", b"second")

    with closing(Comic(path)) as comic:
        assert comic.read_page(1) == b"second"
        assert comic.read_page(0) == b"first"
        assert comic.read_page(2) == b"last"
