from pathlib import Path

from rarfile import RarFile, config
from rarfile.backend import tool_setup

from .archive import Archive, ArchiveEntry


class Cbr(Archive):
    """Read unencrypted, non-solid RAR archives with bsdtar.

    Duplicate names and bsdtar pattern matching can affect member selection
    even with strict parsing and CRC checks.
    """

    def __init__(self, path: Path) -> None:
        # These process-wide rarfile settings select bsdtar and avoid
        # temporary archives during page reads.
        config.USE_EXTRACT_HACK = 0
        tool_setup(unrar=False, unar=False, bsdtar=True, sevenzip=False, force=True)
        self._archive = RarFile(path, errors="strict", crc_check=True)

        try:
            if self._archive.needs_password() or self._archive.is_solid():
                raise ValueError("Encrypted and solid RAR archives are unsupported")

            self._members = [info for info in self._archive.infolist() if info.is_file()]
        except BaseException:
            self.close()
            raise

    def entries(self) -> list[ArchiveEntry]:
        return [ArchiveEntry(index, member.filename) for index, member in enumerate(self._members)]

    def read(self, entry: ArchiveEntry) -> bytes:
        return self._archive.read(self._members[entry.index])

    def close(self) -> None:
        self._archive.close()
