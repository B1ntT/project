import pytest

from src.processing import filter_by_state, sort_by_date


def test_filter_by_state_default(operations: list[dict]) -> None:
    result = filter_by_state(operations)
    assert [item["id"] for item in result] == [41428829, 939719570]


@pytest.mark.parametrize(
    ("state", "expected_ids"),
    [
        ("EXECUTED", [41428829, 939719570]),
        ("CANCELED", [615064591, 594226727]),
        ("PENDING", []),
    ],
)
def test_filter_by_state(
    operations: list[dict],
    state: str,
    expected_ids: list[int],
) -> None:
    result = filter_by_state(operations, state)
    assert [item["id"] for item in result] == expected_ids


def test_filter_by_state_does_not_mutate(operations: list[dict]) -> None:
    before = [item.copy() for item in operations]
    filter_by_state(operations, "CANCELED")
    assert operations == before


def test_sort_by_date_descending_default(operations: list[dict]) -> None:
    result = sort_by_date(operations)
    assert [item["id"] for item in result] == [
        41428829,
        615064591,
        594226727,
        939719570,
    ]


def test_sort_by_date_ascending(operations: list[dict]) -> None:
    result = sort_by_date(operations, reverse=False)
    assert [item["id"] for item in result] == [
        939719570,
        594226727,
        615064591,
        41428829,
    ]


def test_sort_by_date_keeps_equal_dates_stable() -> None:
    items = [
        {"id": 1, "state": "EXECUTED", "date": "2020-01-01T00:00:00.000000"},
        {"id": 2, "state": "EXECUTED", "date": "2020-01-01T00:00:00.000000"},
        {"id": 3, "state": "CANCELED", "date": "2021-01-01T00:00:00.000000"},
    ]
    result = sort_by_date(items)
    assert [item["id"] for item in result] == [3, 1, 2]


def test_sort_by_date_missing_date_raises(operations: list[dict]) -> None:
    broken = [{"id": 1, "state": "EXECUTED"}]
    with pytest.raises(KeyError):
        sort_by_date(broken)
