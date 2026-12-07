import pytest

from src.search import process_bank_operations, process_bank_search


@pytest.fixture
def operations() -> list[dict]:
    return [
        {"id": 1, "description": "Перевод организации"},
        {"id": 2, "description": "Перевод с карты на карту"},
        {"id": 3, "description": "Открытие вклада"},
    ]


@pytest.mark.parametrize(
    ("query", "expected_ids"),
    [
        ("перевод", [1, 2]),
        ("КАРТЫ", [2]),
        ("вклад", [3]),
        ("нет такого", []),
    ],
)
def test_process_bank_search(
    operations: list[dict], query: str, expected_ids: list[int]
) -> None:
    result = process_bank_search(operations, query)
    assert [item["id"] for item in result] == expected_ids


def test_process_bank_operations(operations: list[dict]) -> None:
    categories = ["Перевод организации", "Открытие вклада", "Неизвестно"]
    assert process_bank_operations(operations, categories) == {
        "Перевод организации": 1,
        "Открытие вклада": 1,
        "Неизвестно": 0,
    }
