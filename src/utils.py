import json
from pathlib import Path
from typing import Any

from src.logging_config import get_logger

logger = get_logger("utils")


def read_json_file(path: str | Path) -> list[dict[str, Any]]:
    try:
        logger.debug("Чтение JSON-файла: %s", path)
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        logger.error("Ошибка чтения JSON-файла %s: %s", path, error)
        return []
    if not isinstance(data, list):
        logger.error("JSON-файл не содержит список: %s", path)
        return []
    logger.debug("Прочитано записей: %s", len(data))
    return [item for item in data if isinstance(item, dict)]
