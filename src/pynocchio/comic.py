"""Index a CBZ, CBT or CBR without extracting its contents."""

import re
import sys
import zlib
from collections import Counter
from collections.abc import Iterable
from lzma import LZMAError
from pathlib import Path
from tarfile import TarFile, TarInfo
from zipfile import BadZipFile, ZipFile, ZipInfo

from rarfile import RarFile, RarInfo, config
from rarfile.backend import tool_setup

_READ_ERRORS: tuple[type[Exception], ...] = (RuntimeError, EOFError, zlib.error, LZMAError)
if sys.version_info >= (3, 14):
    from compression.zstd import ZstdError

    _READ_ERRORS += (ZstdError,)

_IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")


def _name(entry: ZipInfo | TarInfo | RarInfo) -> str:
    return entry.name if isinstance(entry, TarInfo) else entry.filename


def _natural_key(entry: ZipInfo | TarInfo | RarInfo) -> list[str | int]:
    parts = re.split(r"([0-9]+)", _name(entry).casefold())
    return [int(part) if i % 2 else part for i, part in enumerate(parts)]


class Comic:
    def __init__(self, path: Path) -> None:
        self._archive: ZipFile | TarFile | RarFile
        if path.suffix.lower() == ".cbt":
            self._archive = TarFile.open(path, "r:")
        elif path.suffix.lower() == ".cbr":
            config.USE_EXTRACT_HACK = 0
            tool_setup(unrar=False, unar=False, bsdtar=True, sevenzip=False, force=True)
            self._archive = RarFile(path, errors="strict", crc_check=True)
        else:
            try:
                self._archive = ZipFile(path)
            except NotImplementedError as error:
                raise BadZipFile("Unsupported ZIP version") from error

        try:
            entries: Iterable[ZipInfo | TarInfo | RarInfo]
            if isinstance(self._archive, TarFile):
                entries = (member for member in self._archive if member.isfile())
            elif isinstance(self._archive, RarFile):
                if self._archive.needs_password() or self._archive.is_solid():
                    raise ValueError("Encrypted and solid RAR archives are unsupported")
                entries = (info for info in self._archive.infolist() if info.is_file())
            else:
                entries = (info for info in self._archive.infolist() if not info.is_dir())
            self._pages = sorted(
                (entry for entry in entries if _name(entry).lower().endswith(_IMAGE_SUFFIXES)),
                key=_natural_key,
            )
            if not self._pages:
                raise ValueError("No supported images in this archive")
            if isinstance(self._archive, RarFile):
                # rarfile strips trailing slashes even when looking up a RarInfo.
                counts = Counter(info.filename.rstrip("/") for info in self._archive.infolist())
                if any(counts[_name(page)] > 1 for page in self._pages):
                    raise ValueError("Duplicate RAR page names")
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

        if isinstance(self._archive, RarFile):
            assert isinstance(entry, RarInfo)
            return self._archive.read(entry)

        assert isinstance(entry, ZipInfo)
        try:
            return self._archive.read(entry)
        except _READ_ERRORS as error:
            raise BadZipFile("Cannot decompress page") from error

    def close(self) -> None:
        self._archive.close()
