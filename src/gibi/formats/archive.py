from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ArchiveEntry:
    """Identify a member within one open archive.

    The index selects a slot in the backend's retained member list. Preserve
    it through filtering and sorting, since names can repeat and page
    positions can differ from member indices.
    """

    index: int
    name: str


class Archive(ABC):
    """Own the archive handle and read individual members on demand.

    Implementations must close an acquired handle if initialization fails,
    then re-raise the error. After successful construction the caller owns
    the archive and must close it when finished.
    """

    @abstractmethod
    def entries(self) -> list[ArchiveEntry]:
        """List candidate members before image filtering and page ordering."""
        ...

    @abstractmethod
    def read(self, entry: ArchiveEntry) -> bytes:
        """Return member bytes for an entry obtained from this open archive."""
        ...

    @abstractmethod
    def close(self) -> None:
        """Release the archive's resources after the last read."""
        ...
