"""Index comic pages without extracting their contents."""

import re
from pathlib import Path

from .formats.archive import Archive, ArchiveEntry
from .formats.cb7 import Cb7
from .formats.cbr import Cbr
from .formats.cbt import Cbt
from .formats.cbz import Cbz

_IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp")


def _natural_key(entry: ArchiveEntry) -> list[str | int]:
    parts = re.split(r"([0-9]+)", entry.name.casefold())

    return [int(part) if i % 2 else part for i, part in enumerate(parts)]


class Comic:
    def __init__(self, path: Path) -> None:
        self._archive: Archive
        suffix = path.suffix.lower()

        if suffix == ".cbz":
            self._archive = Cbz(path)
        elif suffix == ".cbr":
            self._archive = Cbr(path)
        elif suffix == ".cbt":
            self._archive = Cbt(path)
        elif suffix == ".cb7":
            self._archive = Cb7(path)
        else:
            raise ValueError(f"Unsupported comic extension: {suffix!r}")

        try:
            entries = self._archive.entries()
            self._pages = sorted(
                (entry for entry in entries if entry.name.lower().endswith(_IMAGE_SUFFIXES)),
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

        return self._archive.read(self._pages[index])

    def close(self) -> None:
        self._archive.close()
