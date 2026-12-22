from pathlib import Path
from tarfile import TarFile

from .archive import Archive, ArchiveEntry


class Cbt(Archive):
    """Read regular files from uncompressed TAR archives.

    Retain TarInfo objects to distinguish members with identical names.
    """

    def __init__(self, path: Path) -> None:
        self._archive = TarFile.open(path, "r:")

        try:
            self._members = [member for member in self._archive if member.isfile()]
        except BaseException:
            self.close()
            raise

    def entries(self) -> list[ArchiveEntry]:
        return [ArchiveEntry(index, member.name) for index, member in enumerate(self._members)]

    def read(self, entry: ArchiveEntry) -> bytes:
        """Read and close the member stream or raise ValueError if none is available."""
        stream = self._archive.extractfile(self._members[entry.index])

        if stream is None:
            raise ValueError("Cannot read TAR page")

        with stream:
            return stream.read()

    def close(self) -> None:
        self._archive.close()
