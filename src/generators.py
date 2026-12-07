from typing import Iterable, Iterator


def filter_by_currency(
    transactions: Iterable[dict], currency: str
) -> Iterator[dict]:
    """Возвращает транзакции с указанной валютой."""
    return (
        transaction
        for transaction in transactions
        if transaction.get("operationAmount", {})
        .get("currency", {})
        .get("code")
        == currency
    )


def transaction_descriptions(transactions: Iterable[dict]) -> Iterator[str]:
    """По очереди возвращает описания транзакций."""
    for transaction in transactions:
        yield transaction.get("description", "")


def card_number_generator(start: int, stop: int) -> Iterator[str]:
    """Генерирует номера карт в заданном диапазоне включительно."""
    for number in range(start, stop + 1):
        digits = f"{number:016d}"
        yield " ".join(digits[index:index + 4] for index in range(0, 16, 4))
