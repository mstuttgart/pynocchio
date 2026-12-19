"""Index a CBZ or CBT without extracting its contents."""

import re
import sys
import zlib
from collections.abc import Iterable
from lzma import LZMAError
from pathlib import Path
from tarfile import TarFile, TarInfo
from zipfile import BadZipFile, ZipFile, ZipInfo

_READ_ERRORS: tuple[type[Exception], ...] = (RuntimeError, EOFError, zlib.error, LZMAError)
if sys.version_info >= (3, 14):
    from compression.zstd import ZstdError

    _READ_ERRORS += (ZstdError,)

_IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")


def _name(entry: ZipInfo | TarInfo) -> str:
    return entry.filename if isinstance(entry, ZipInfo) else entry.name


def _natural_key(entry: ZipInfo | TarInfo) -> list[str | int]:
    parts = re.split(r"([0-9]+)", _name(entry).casefold())
    return [int(part) if i % 2 else part for i, part in enumerate(parts)]


class Comic:
    def __init__(self, path: Path) -> None:
        self._archive: ZipFile | TarFile
        if path.suffix.lower() == ".cbt":
            self._archive = TarFile.open(path, "r:")
        else:
            try:
                self._archive = ZipFile(path)
            except NotImplementedError as error:
                raise BadZipFile("Unsupported ZIP version") from error

        try:
            entries: Iterable[ZipInfo | TarInfo]
            if isinstance(self._archive, TarFile):
                entries = (member for member in self._archive if member.isfile())
            else:
                entries = (info for info in self._archive.infolist() if not info.is_dir())
            self._pages = sorted(
                (entry for entry in entries if _name(entry).lower().endswith(_IMAGE_SUFFIXES)),
                key=_natural_key,
            )
            if not self._pages:
                raise ValueError("No supported images in this archive")
        except BaseException:
            self.close()
            raise

    @property
    def page_count(self) -> int:
        return len(self._pages)

    def read_page(self, index: int) -> bytes:
        if not 0 <= index < self.page_count:
            raise IndexError(index)
        entry = self._pages[index]
        if isinstance(self._archive, TarFile):
            assert isinstance(entry, TarInfo)
            page = self._archive.extractfile(entry)
            if page is None:
                raise ValueError("Cannot read TAR page")
            with page:
                return page.read()

        assert isinstance(entry, ZipInfo)
        try:
            return self._archive.read(entry)
        except _READ_ERRORS as error:
            raise BadZipFile("Cannot decompress page") from error

    def close(self) -> None:
        self._archive.close()
