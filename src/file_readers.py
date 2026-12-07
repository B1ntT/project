from pathlib import Path
from typing import Any

import pandas as pd


def read_csv_transactions(path: str | Path) -> list[dict[str, Any]]:
    """Читает транзакции из CSV-файла."""
    try:
        frame = pd.read_csv(path)
    except (OSError, ValueError, pd.errors.ParserError):
        return []
    return frame.to_dict(orient="records")


def read_excel_transactions(path: str | Path) -> list[dict[str, Any]]:
    """Читает транзакции из Excel-файла."""
    try:
        frame = pd.read_excel(path)
    except (OSError, ValueError, ImportError):
        return []
    return frame.to_dict(orient="records")
