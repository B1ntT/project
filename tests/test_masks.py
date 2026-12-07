import pytest

from src.mask import get_mask_account, get_mask_card_number


@pytest.mark.parametrize(
    ("card", "expected"),
    [
        ("1234567812345678", "1234 56** **** 5678"),
        ("1234567890123456", "1234 56** **** 3456"),
        ("12345678", "1234 56** **** 5678"),
    ],
)
def test_get_mask_card_number(card: str, expected: str) -> None:
    assert get_mask_card_number(card) == expected


@pytest.mark.parametrize("card", ["", "1", "1234", "12345678901234567890"])
def test_get_mask_card_number_does_not_fail_on_any_string(card: str) -> None:
    result = get_mask_card_number(card)
    assert isinstance(result, str)
    assert "** ****" in result


@pytest.mark.parametrize(
    ("account", "expected"),
    [
        ("73654108436587612345", "**2345"),
        ("1234", "**1234"),
        ("123456789", "**6789"),
    ],
)
def test_get_mask_account(account: str, expected: str) -> None:
    assert get_mask_account(account) == expected


def test_card_and_account_masks_are_different() -> None:
    card_mask = get_mask_card_number("1234567812345678")
    account_mask = get_mask_account("1234567812345678")
    assert card_mask != account_mask
    assert "*" in card_mask
    assert "*" in account_mask


def test_invalid_card_and_account_are_logged() -> None:
    from src.logging_config import get_logger

    logger = get_logger("masks")
    get_mask_card_number("abc")
    get_mask_account("12")
    for handler in logger.handlers:
        handler.flush()
    text = open("logs/masks.log", encoding="utf-8").read()
    assert "ERROR" in text
    assert "Неверная длина" in text or "Некорректный" in text
