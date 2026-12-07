import pytest

from src.generators import (
    card_number_generator,
    filter_by_currency,
    transaction_descriptions,
)


@pytest.fixture
def transactions() -> list[dict]:
    return [
        {
            "id": 1,
            "description": "Перевод организации",
            "operationAmount": {"currency": {"name": "USD", "code": "USD"}},
        },
        {
            "id": 2,
            "description": "Перевод со счета на счет",
            "operationAmount": {"currency": {"name": "EUR", "code": "EUR"}},
        },
        {
            "id": 3,
            "description": "Перевод с карты на карту",
            "operationAmount": {"currency": {"name": "USD", "code": "USD"}},
        },
    ]


def test_filter_by_currency_returns_iterator(transactions: list[dict]) -> None:
    result = filter_by_currency(transactions, "USD")
    assert iter(result) is result


@pytest.mark.parametrize(
    ("currency", "expected_ids"),
    [
        ("USD", [1, 3]),
        ("EUR", [2]),
        ("RUB", []),
    ],
)
def test_filter_by_currency(
    transactions: list[dict], currency: str, expected_ids: list[int]
) -> None:
    result = filter_by_currency(transactions, currency)
    assert [item["id"] for item in result] == expected_ids


def test_transaction_descriptions(transactions: list[dict]) -> None:
    descriptions = transaction_descriptions(transactions)
    assert next(descriptions) == "Перевод организации"
    assert next(descriptions) == "Перевод со счета на счет"
    assert next(descriptions) == "Перевод с карты на карту"


@pytest.mark.parametrize(
    ("start", "stop", "expected"),
    [
        (1, 3, [
            "0000 0000 0000 0001",
            "0000 0000 0000 0002",
            "0000 0000 0000 0003",
        ]),
        (9, 10, [
            "0000 0000 0000 0009",
            "0000 0000 0000 0010",
        ]),
    ],
)
def test_card_number_generator(
    start: int, stop: int, expected: list[str]
) -> None:
    assert list(card_number_generator(start, stop)) == expected


def test_card_number_generator_stops_before_stop() -> None:
    numbers = card_number_generator(1, 2)
    assert next(numbers) == "0000 0000 0000 0001"
    assert next(numbers) == "0000 0000 0000 0002"
    with pytest.raises(StopIteration):
        next(numbers)
