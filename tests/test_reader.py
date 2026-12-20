import pytest

from pynocchio.reader import Reader


def test_navigation_preserves_original_position() -> None:
    first = Reader(2)

    assert first.index == 0
    assert first.page_number == 1
    assert first.move(-1) == first

    last = first.move(1)

    assert last.index == 1
    assert last.page_number == last.page_count
    assert last.move(1) == last
    assert last.move(-1) == first

    assert first.index == 0


def test_single_page_and_empty_document() -> None:
    only = Reader(1)

    assert only.move(-1) == only.move(1) == only

    with pytest.raises(ValueError):
        Reader(0)


def test_select_page_uses_one_based_numbers() -> None:
    current = Reader(24, 7)

    assert current.select_page("1") == Reader(24)
    assert current.select_page("8") == current
    assert current.select_page("24") == Reader(24, 23)
    assert current.page_number == 8


@pytest.mark.parametrize("text", ["", "0", "25", "-1", "1.5", "1_2", "abc", " 2"])
def test_select_page_rejects_invalid_input(text: str) -> None:
    assert Reader(24).select_page(text) is None
