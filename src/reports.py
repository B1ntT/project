"""Отчёты по транзакциям."""

import json
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional

import pandas as pd

from src.utils import to_jsonable


def report_to_file(
    func: Callable[..., Any] | None = None, *, filename: str | None = None
) -> Callable[..., Any]:
    """Сохраняет результат отчёта в JSON-файл."""

    def decorator(inner: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(inner)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = inner(*args, **kwargs)
            target = Path(filename or f"{inner.__name__}.json")
            if isinstance(result, pd.DataFrame):
                payload: Any = result.to_dict(orient="records")
            else:
                payload = result
            target.write_text(
                json.dumps(to_jsonable(payload), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            return result

        return wrapper

    if func is not None:
        return decorator(func)
    return decorator


def _parse_date(value: str | None) -> pd.Timestamp:
    if value is None:
        return pd.Timestamp(datetime.now())
    return pd.to_datetime(value, dayfirst=True)


@report_to_file
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> pd.DataFrame:
    """Возвращает траты по категории за последние три месяца."""
    end = _parse_date(date)
    start = end - pd.DateOffset(months=3)
    frame = transactions.copy()
    frame["Дата операции"] = pd.to_datetime(frame["Дата операции"], errors="coerce")
    amounts = pd.to_numeric(frame["Сумма платежа"], errors="coerce").fillna(0)
    mask = (
        frame["Дата операции"].between(start, end)
        & frame["Категория"].astype(str).str.casefold().eq(category.casefold())
        & (amounts < 0)
    )
    result = frame.loc[mask, ["Дата операции", "Сумма платежа", "Категория", "Описание"]].copy()
    result["Сумма платежа"] = result["Сумма платежа"].abs()
    return result.reset_index(drop=True)
