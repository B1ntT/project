def filter_by_state(data: list, state: str = "EXECUTED") -> list:
    return [item for item in data if item.get("state") == state]


def sort_by_date(data: list, reverse: bool = True) -> list:
    return sorted(data, key=lambda item: item["date"], reverse=reverse)
