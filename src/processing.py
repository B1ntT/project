def filter_by_state(data: list, state: str = "EXECUTED") -> list:
    """Фильтрует список словарей по значению ключа ``state``.

    :param data: список словарей для фильтрации
    :param state: значение ключа ``state`` для фильтрации
    :return: новый список словарей с заданным статусом
    """
    return [item for item in data if item.get("state") == state]


def sort_by_date(data: list, reverse: bool = True) -> list:
    """Сортирует список словарей по значению ключа ``date``.

    :param data: список словарей для сортировки
    :param reverse: True — по убыванию, False — по возрастанию
    :return: новый отсортированный список словарей
    """
    return sorted(data, key=lambda item: item["date"], reverse=reverse)
