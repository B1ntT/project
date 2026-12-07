from src.logging_config import get_logger

logger = get_logger("masks")


def get_mask_card_number(card_number: str) -> str:
    if not isinstance(card_number, str) or not card_number.isdigit():
        logger.error("Некорректный номер карты: %r", card_number)
    elif len(card_number) != 16:
        logger.error("Неверная длина номера карты: %s", len(card_number))
    else:
        logger.debug("Маскирование карты")
    return f"{card_number[:4]} {card_number[4:6]}** **** {card_number[-4:]}"


def get_mask_account(account_number: str) -> str:
    if not isinstance(account_number, str) or not account_number.isdigit():
        logger.error("Некорректный номер счета: %r", account_number)
    elif len(account_number) < 4:
        logger.error("Слишком короткий номер счета: %s", account_number)
    else:
        logger.debug("Маскирование счета")
    return f"**{account_number[-4:]}"
