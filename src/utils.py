import json
from pathlib import Path
from typing import Any


def read_json_file(path: str | Path) -> list[dict[str, Any]]:
    """Читает список транзакций из JSON-файла."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]
