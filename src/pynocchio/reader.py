"""Page position and navigation bounds."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reader:
    page_count: int
    index: int = 0

    def __post_init__(self) -> None:
        if not 0 <= self.index < self.page_count:
            raise ValueError("Page outside document")

    @property
    def page_number(self) -> int:
        return self.index + 1

    def move(self, offset: int) -> "Reader":
        target = self.index + offset

        if 0 <= target < self.page_count:
            return Reader(self.page_count, target)

        return self

    def select_page(self, text: str) -> "Reader | None":
        """Return the requested one-based position, or None for invalid input."""
        if not text.isdecimal():
            return None

        try:
            return Reader(self.page_count, int(text) - 1)
        except ValueError:
            return None
