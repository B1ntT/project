import re
from collections import Counter
from typing import Any


def process_bank_search(
    data: list[dict[str, Any]], search: str
) -> list[dict[str, Any]]:
    """Ищет транзакции по тексту в описании."""
    return [
        item
        for item in data
        if re.search(search, str(item.get("description", "")), re.IGNORECASE)
    ]


def process_bank_operations(
    data: list[dict[str, Any]], categories: list[str]
) -> dict[str, int]:
    """Считает количество операций по категориям описаний."""
    counts = Counter(str(item.get("description", "")) for item in data)
    return {category: counts.get(category, 0) for category in categories}
