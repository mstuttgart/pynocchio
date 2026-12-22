import zlib
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from .archive import Archive, ArchiveEntry


class Cbz(Archive):
    """Read ZIP members by ZipInfo so duplicate names remain distinct.

    Unsupported ZIP versions raise BadZipFile on open. Encrypted members,
    unsupported compression and zlib errors raise BadZipFile on read.
    """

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
        member = self._members[entry.index]

        if member.flag_bits & 1:
            raise BadZipFile("Encrypted ZIP members are unsupported")

        try:
            return self._archive.read(member)
        except (zlib.error, NotImplementedError) as error:
            raise BadZipFile("Cannot decompress ZIP member") from error

    def close(self) -> None:
        self._archive.close()
