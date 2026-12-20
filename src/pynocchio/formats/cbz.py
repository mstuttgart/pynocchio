from pathlib import Path
from zipfile import BadZipFile, ZipFile

from .archive import Archive, ArchiveEntry


class Cbz(Archive):
    def __init__(self, path: Path) -> None:
        try:
            self._archive = ZipFile(path)
        except NotImplementedError as error:
            raise BadZipFile("Unsupported ZIP version") from error

        try:
            self._members = self._archive.infolist()
        except BaseException:
            self.close()
            raise

    def entries(self) -> list[ArchiveEntry]:
        return [ArchiveEntry(index, member.filename) for index, member in enumerate(self._members)]

    def read(self, entry: ArchiveEntry) -> bytes:
        return self._archive.read(self._members[entry.index])

    def close(self) -> None:
        self._archive.close()
