"""Page position and navigation bounds."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reader:
    page_count: int
    index: int = 0

    def __post_init__(self) -> None:
        if not 0 <= self.index < self.page_count:
            raise ValueError("Page outside document")

    def move(self, offset: int) -> "Reader":
        target = self.index + offset

        if 0 <= target < self.page_count:
            return Reader(self.page_count, target)

        return self
