import pytest

from src.widget import get_date, mask_account_card


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Счет 73654108436587612345", "Счет **2345"),
        (
            "Visa Platinum 1234567812345678",
            "Visa Platinum 1234 56** **** 5678",
        ),
        ("Maestro 1234567890123456", "Maestro 1234 56** **** 3456"),
    ],
)
def test_mask_account_card(value: str, expected: str) -> None:
    """Распознаёт карту или счёт и применяет нужную маску."""
    assert mask_account_card(value) == expected


@pytest.mark.parametrize("value", ["", "Счет", "1234567890123456"])
def test_mask_account_card_without_number_raises(value: str) -> None:
    """Без отдельного номера функция не может разобрать строку."""
    with pytest.raises(ValueError):
        mask_account_card(value)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2019-07-03T18:35:29.512364", "03.07.2019"),
        ("2018-10-14T08:21:33.419441", "14.10.2018"),
        ("2020-01-01T00:00:00.000001", "01.01.2020"),
    ],
)
def test_get_date(value: str, expected: str) -> None:
    """Преобразует ISO-дату в формат ДД.ММ.ГГГГ."""
    assert get_date(value) == expected


@pytest.mark.parametrize(
    "value",
    ["", "2019-07-03", "03.07.2019", "not-a-date"],
)
def test_get_date_invalid_format_raises(value: str) -> None:
    """Некорректная дата не должна молча превращаться в другую."""
    with pytest.raises(ValueError):
        get_date(value)
