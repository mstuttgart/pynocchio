from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ArchiveEntry:
    index: int
    name: str


class Archive(ABC):
    @abstractmethod
    def entries(self) -> list[ArchiveEntry]: ...

    @abstractmethod
    def read(self, entry: ArchiveEntry) -> bytes: ...

    @abstractmethod
    def close(self) -> None: ...
