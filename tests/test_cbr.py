"""CBR indexing and reading with the installed bsdtar backend."""

import tempfile
from contextlib import closing
from pathlib import Path

import pytest
from rarfile.errors import BadRarFile, NotRarFile

from pynocchio.comic import Comic

FIXTURES = Path(__file__).parent / "fixtures"


def test_rar3_compressed_and_stored_pages() -> None:
    expected = b"".join(b"%03d\n" % i for i in range(512))
    with closing(Comic(FIXTURES / "rar3.cbr")) as comic:
        assert comic.page_count == 2
        assert comic.read_page(0) == expected
        assert comic.read_page(1) == expected


def test_rar5_natural_order_and_random_access() -> None:
    with closing(Comic(FIXTURES / "pages.cbr")) as comic:
        assert comic.page_count == 2
        for index, value in [(0, b"C"), (1, b"B"), (0, b"C")]:
            assert comic.read_page(index) == value * 4096


def test_pages_are_read_on_demand(tmp_path: Path) -> None:
    path = tmp_path / "book.CBR"
    path.write_bytes((FIXTURES / "pages.cbr").read_bytes())
    with closing(Comic(path)) as comic:
        path.unlink()
        with pytest.raises((OSError, BadRarFile)):
            comic.read_page(0)


def test_special_names_and_crc_failure() -> None:
    with closing(Comic(FIXTURES / "patterns.cbr")) as comic:
        assert comic.read_page(0) == b"C" * 4096  # -page.jpg
        # bsdtar selects page2.jpg for page[2].jpg in this archive.
        with pytest.raises(BadRarFile, match="CRC"):
            comic.read_page(2)
        assert comic.read_page(1) == b"B" * 4096


@pytest.mark.parametrize("name", ["solid", "encrypted", "protected", "duplicate"])
def test_unsupported_archives(name: str) -> None:
    with pytest.raises(ValueError, match=r"Encrypted|Duplicate"):
        Comic(FIXTURES / f"{name}.cbr")


@pytest.mark.parametrize("data", [b"", b"invalid"])
def test_invalid_archive(tmp_path: Path, data: bytes) -> None:
    path = tmp_path / "invalid.cbr"
    path.write_bytes(data)
    with pytest.raises(NotRarFile):
        Comic(path)


def test_comment_cleanup_without_supported_pages(tmp_path: Path) -> None:
    previous = tempfile.tempdir
    try:
        tempfile.tempdir = str(tmp_path)
        with pytest.raises(ValueError, match="No supported images"):
            Comic(FIXTURES / "comments.cbr")
        assert not list(tmp_path.iterdir())
    finally:
        tempfile.tempdir = previous


def test_directory_collides_with_page_name() -> None:
    with pytest.raises(ValueError, match="Duplicate"):
        Comic(FIXTURES / "collision.cbr")


def test_stored_rar3_page_truncated_after_indexing(tmp_path: Path) -> None:
    path = tmp_path / "book.cbr"
    path.write_bytes((FIXTURES / "rar3.cbr").read_bytes())
    with closing(Comic(path)) as comic:
        path.write_bytes(b"")
        with pytest.raises(BadRarFile):
            comic.read_page(1)
