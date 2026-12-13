"""Консольное приложение для работы с самолетами."""

import argparse
import json
from typing import Iterable

from src.api import AeroplaneAPI, ExternalAPIError, OpenSkyAPI
from src.models import Aeroplane
from src.storage import JSONSaver


def top_by_altitude(aeroplanes: Iterable[Aeroplane], limit: int) -> list[Aeroplane]:
    """Возвращает топ самолетов по высоте полета."""
    return sorted(aeroplanes, key=lambda item: item.altitude, reverse=True)[:limit]


def collect(api: AeroplaneAPI, country: str, output: str = "aeroplanes.json") -> list[Aeroplane]:
    """Загружает и сохраняет самолеты выбранной страны."""
    raw = api.get_aeroplanes(country)
    aeroplanes = Aeroplane.cast_to_object_list(raw)
    saver = JSONSaver(output)
    for aeroplane in aeroplanes:
        saver.add_aeroplane(aeroplane)
    return aeroplanes


def main() -> None:
    parser = argparse.ArgumentParser(description="Трекер самолетов OpenSky")
    parser.add_argument("--country", help="Страна для поиска")
    parser.add_argument("--top", type=int, default=5, help="Количество самолетов")
    parser.add_argument("--registration-country", help="Страна регистрации")
    parser.add_argument("--output", default="aeroplanes.json")
    args = parser.parse_args()
    api = OpenSkyAPI()
    country = args.country or input("Введите страну: ").strip()
    try:
        aeroplanes = collect(api, country, args.output)
    except ExternalAPIError as error:
        print(f"Ошибка API: {error}")
        return
    if args.registration_country:
        aeroplanes = [
            item
            for item in aeroplanes
            if item.origin_country.casefold() == args.registration_country.casefold()
        ]
    print(
        json.dumps(
            [item.to_dict() for item in top_by_altitude(aeroplanes, args.top)],
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
