"""Сервисы для поиска по операциям."""

from typing import Any

import pandas as pd

from src.utils import format_date, to_jsonable


def _row_to_dict(row: pd.Series) -> dict[str, Any]:
    data = row.to_dict()
    if "Дата операции" in data:
        data["Дата операции"] = format_date(data["Дата операции"])
    return to_jsonable(data)


def simple_search(transactions: pd.DataFrame, query: str) -> list[dict[str, Any]]:
    """Ищет операции по подстроке в описании или категории."""
    needle = query.casefold().strip()
    if not needle:
        return []
    description = transactions["Описание"].fillna("").astype(str).str.casefold()
    category = transactions["Категория"].fillna("").astype(str).str.casefold()
    mask = description.str.contains(needle, regex=False) | category.str.contains(
        needle, regex=False
    )
    rows = (row for _, row in transactions.loc[mask].iterrows())
    return list(map(_row_to_dict, rows))
