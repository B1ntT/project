"""Общие функции для работы с данными и настройками."""

import json
from pathlib import Path
from typing import Any

import pandas as pd


def read_transactions(path: str | Path) -> pd.DataFrame:
    """Читает Excel-файл с операциями и приводит дату операции к datetime."""
    frame = pd.read_excel(path)
    frame["Дата операции"] = pd.to_datetime(
        frame["Дата операции"], dayfirst=True, errors="coerce"
    )
    return frame


def read_user_settings(path: str | Path) -> dict[str, Any]:
    """Читает настройки пользователя из JSON-файла."""
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    return {
        "user_currencies": list(data.get("user_currencies", [])),
        "user_stocks": list(data.get("user_stocks", [])),
    }


def filter_by_period(
    transactions: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp
) -> pd.DataFrame:
    """Оставляет операции за период включительно."""
    dates = pd.to_datetime(transactions["Дата операции"], errors="coerce")
    return transactions.loc[(dates >= start) & (dates <= end)].copy()


def format_date(value: Any) -> str:
    """Форматирует дату в виде dd.mm.yyyy."""
    return pd.Timestamp(value).strftime("%d.%m.%Y")


def to_jsonable(value: Any) -> Any:
    """Преобразует pandas и datetime значения в JSON-совместимые."""
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, dict):
        return {key: to_jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [to_jsonable(item) for item in value]
    return value
