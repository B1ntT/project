import os
from typing import Any

import requests


def _amount_and_currency(transaction: dict[str, Any]) -> tuple[float, str]:
    operation_amount = transaction.get("operationAmount", transaction)
    amount = float(
        operation_amount.get("amount", transaction.get("amount", 0))
    )
    currency_data = operation_amount.get("currency", {})
    if isinstance(currency_data, dict):
        currency = currency_data.get("code", "")
    else:
        currency = currency_data
    currency = currency or transaction.get("currency", "")
    return amount, str(currency)


def convert_to_rub(transaction: dict[str, Any]) -> float:
    """Возвращает сумму транзакции в рублях."""
    amount, currency = _amount_and_currency(transaction)
    if currency == "RUB":
        return amount
    if currency not in ("USD", "EUR"):
        raise ValueError("Неподдерживаемая валюта")
    response = requests.get(
        "https://api.apilayer.com/exchangerates_data/convert",
        params={"to": "RUB", "from": currency, "amount": str(amount)},
        headers={"apikey": os.getenv("EXCHANGE_API_KEY", "")},
        timeout=10,
    )
    response.raise_for_status()
    return float(response.json()["result"])
