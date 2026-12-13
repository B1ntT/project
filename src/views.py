"""Генерация JSON-ответов для страницы «Главная»."""

import csv
import logging
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Any, Callable

import pandas as pd
import requests

from src.utils import (
    filter_by_period,
    format_date,
    read_transactions,
    read_user_settings,
)

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "operations.xlsx"
SETTINGS_FILE = BASE_DIR / "user_settings.json"


def get_greeting(moment: datetime) -> str:
    """Возвращает приветствие по времени суток."""
    hour = moment.hour
    if 6 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def get_cards(transactions: pd.DataFrame) -> list[dict[str, Any]]:
    """Считает расходы и кешбэк по каждой карте."""
    result = []
    frame = transactions.copy()
    if "Статус" in frame.columns:
        frame = frame.loc[frame["Статус"] == "OK"]
    frame = frame.loc[frame["Номер карты"].notna()]
    for card, group in frame.groupby("Номер карты", sort=False):
        amounts = pd.to_numeric(group["Сумма платежа"], errors="coerce").fillna(0)
        spent = round(abs(float(amounts[amounts < 0].sum())), 2)
        digits = str(card).replace("*", "").strip()[-4:]
        if not digits:
            continue
        result.append(
            {
                "last_digits": digits,
                "total_spent": spent,
                "cashback": round(spent / 100, 2),
            }
        )
    return result


def get_top_transactions(transactions: pd.DataFrame, limit: int = 5) -> list[dict[str, Any]]:
    """Возвращает крупнейшие операции по сумме платежа."""
    frame = transactions.copy()
    frame["Сумма платежа"] = pd.to_numeric(frame["Сумма платежа"], errors="coerce")
    frame = frame.dropna(subset=["Сумма платежа"])
    frame = frame.sort_values("Сумма платежа", ascending=False).head(limit)
    result = []
    for _, row in frame.iterrows():
        result.append(
            {
                "date": format_date(row["Дата операции"]),
                "amount": round(float(row["Сумма платежа"]), 2),
                "category": str(row.get("Категория", "")),
                "description": str(row.get("Описание", "")),
            }
        )
    return result


def _request_json(url: str, requester: Callable[..., Any]) -> dict[str, Any]:
    response = requester(url, timeout=10)
    response.raise_for_status()
    return response.json()


def get_currency_rates(
    currencies: list[str], requester: Callable[..., Any] = requests.get
) -> list[dict[str, Any]]:
    """Возвращает курсы валют к рублю."""
    result = []
    rates: dict[str, Any] = {}
    for url in (
        "https://api.exchangerate-api.com/v4/latest/RUB",
        "https://open.er-api.com/v6/latest/RUB",
    ):
        try:
            payload = _request_json(url, requester)
            rates = payload.get("rates") or {}
            if rates:
                break
        except Exception as error:
            logger.warning("Не удалось получить курсы валют: %s", error)
    for currency in currencies:
        code = str(currency).upper()
        if code == "RUB":
            rate = 1.0
        else:
            value = rates.get(code)
            if not value:
                continue
            rate = round(1 / float(value), 2)
        result.append({"currency": code, "rate": rate})
    return result


def _stock_price(symbol: str, requester: Callable[..., Any]) -> float | None:
    yahoo_url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        "?range=1d&interval=1m"
    )
    try:
        response = requester(
            yahoo_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10
        )
        response.raise_for_status()
        payload = response.json()
        result = payload["chart"]["result"][0]
        price = result["meta"].get("regularMarketPrice")
        if price is None:
            closes = result["indicators"]["quote"][0]["close"]
            price = next((value for value in reversed(closes) if value is not None), None)
        if price is not None:
            return round(float(price), 2)
    except Exception as error:
        logger.warning("Yahoo не отдал цену %s: %s", symbol, error)
    url = (
        "https://stooq.com/q/l/?s="
        f"{symbol.lower()}.us&f=sd2t2ohlcv&h&e=csv"
    )
    try:
        response = requester(url, timeout=10)
        response.raise_for_status()
        rows = list(csv.DictReader(StringIO(response.text)))
        if not rows:
            return None
        close = rows[0].get("Close")
        if not close or close == "N/D":
            return None
        return round(float(close), 2)
    except Exception as error:
        logger.warning("Не удалось получить цену %s: %s", symbol, error)
        return None


def get_stock_prices(
    stocks: list[str], requester: Callable[..., Any] = requests.get
) -> list[dict[str, Any]]:
    """Возвращает цены акций из S&P 500."""
    result = []
    for stock in stocks:
        symbol = str(stock).upper()
        price = _stock_price(symbol, requester)
        if price is not None:
            result.append({"stock": symbol, "price": price})
    return result


def main_page(
    date_time: str,
    transactions: pd.DataFrame | None = None,
    settings: dict[str, Any] | None = None,
    currency_fetcher: Callable[..., Any] = get_currency_rates,
    stock_fetcher: Callable[..., Any] = get_stock_prices,
) -> dict[str, Any]:
    """Формирует ответ для главной страницы."""
    moment = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S")
    frame = transactions if transactions is not None else read_transactions(DATA_FILE)
    config = settings if settings is not None else read_user_settings(SETTINGS_FILE)
    start = pd.Timestamp(moment.date().replace(day=1))
    end = pd.Timestamp(moment)
    month = filter_by_period(frame, start, end)
    currencies = config.get("user_currencies", [])
    stocks = config.get("user_stocks", [])
    return {
        "greeting": get_greeting(moment),
        "cards": get_cards(month),
        "top_transactions": get_top_transactions(month),
        "currency_rates": currency_fetcher(currencies),
        "stock_prices": stock_fetcher(stocks),
    }
