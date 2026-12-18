"""Index a CBZ without extracting its contents."""

import re
import zlib
from pathlib import Path
from zipfile import BadZipFile, ZipFile, ZipInfo

_IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")


def _natural_key(entry: ZipInfo) -> list[str | int]:
    parts = re.split(r"([0-9]+)", entry.filename.casefold())
    return [int(part) if i % 2 else part for i, part in enumerate(parts)]


class Document:
    def __init__(self, path: Path) -> None:
        self._archive = ZipFile(path)
        try:
            self._pages = sorted(
                (
                    entry
                    for entry in self._archive.infolist()
                    if not entry.is_dir() and entry.filename.lower().endswith(_IMAGE_SUFFIXES)
                ),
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
        try:
            return self._archive.read(self._pages[index])
        except (RuntimeError, EOFError, zlib.error) as error:
            raise BadZipFile("Cannot decompress page") from error

    def close(self) -> None:
        self._archive.close()
