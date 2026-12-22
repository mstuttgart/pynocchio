from contextlib import suppress
from lzma import LZMAError
from pathlib import Path

from py7zr import SevenZipFile
from py7zr.exceptions import ArchiveError
from py7zr.io import BytesIOFactory, Py7zIO

from .archive import Archive, ArchiveEntry


class Cb7(Archive):
    """Read non-solid 7-Zip archives with individually selectable files."""

    def __init__(self, path: Path) -> None:
        """Reject encrypted or solid archives and duplicate file names with ValueError.

        Indices refer to the full listing, but py7zr selects extraction
        targets by name, so regular file names must be unique.
        """
        self._archive = SevenZipFile(path, "r")

        try:
            if self._archive.needs_password() or self._archive.archiveinfo().solid:
                raise ValueError("Encrypted and solid 7z archives are unsupported")

            self._members = self._archive.list()
            names = [member.filename for member in self._members if member.is_file]

            if len(names) != len(set(names)):
                raise ValueError("Duplicate 7z file names are unsupported")
        except BaseException:
            with suppress(OSError, ArchiveError):
                self.close()
            raise

    def entries(self) -> list[ArchiveEntry]:
        return [
            ArchiveEntry(index, member.filename)
            for index, member in enumerate(self._members)
            if member.is_file
        ]

    def read(self, entry: ArchiveEntry) -> bytes:
        """Extract one member into a fresh in-memory writer.

        Translate EOFError and LZMAError during extraction to ArchiveError.
        Raise ValueError if the requested name is missing from the output.
        The declared size does not strictly limit memory use.
        """
        member = self._members[entry.index]
        factory = BytesIOFactory(member.uncompressed)

        try:
            try:
                self._archive.extract(targets=[member.filename], factory=factory)
            except (EOFError, LZMAError) as error:
                raise ArchiveError("Cannot decompress 7z page") from error

            # py7zr may sanitize the output name. Never guess a different key.
            try:
                stream: Py7zIO = factory.get(member.filename)  # type: ignore[no-untyped-call]
            except KeyError as error:
                raise ValueError("Cannot resolve 7z page name") from error

            data = stream.read()
        except BaseException:
            # Reset for the next extraction without masking the read error
            # with an expected reset failure. After success, let reset errors propagate.
            with suppress(OSError, ArchiveError):
                self._archive.reset()
            raise

        self._archive.reset()
        return data

    def close(self) -> None:
        self._archive.close()
