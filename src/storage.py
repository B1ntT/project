"""Хранилища информации о самолетах."""

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from src.models import Aeroplane


class AeroplaneStorage(ABC):
    """Абстрактное хранилище самолетов."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолет в хранилище."""

    @abstractmethod
    def get_aeroplanes(self, **criteria: Any) -> list[Aeroplane]:
        """Возвращает самолеты по критериям."""

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет самолет из хранилища."""


class JSONSaver(AeroplaneStorage):
    """Хранит самолеты в JSON-файле."""

    def __init__(self, path: str | Path = "aeroplanes.json") -> None:
        self.path = Path(path)
        self._items: list[Aeroplane] = self._load()

    def _load(self) -> list[Aeroplane]:
        if not self.path.exists():
            return []
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        return [Aeroplane(**item) for item in payload if isinstance(item, dict)]

    def _save(self) -> None:
        self.path.write_text(
            json.dumps(
                [item.to_dict() for item in self._items],
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        self._items = [item for item in self._items if item.icao24 != aeroplane.icao24]
        self._items.append(aeroplane)
        self._save()

    def get_aeroplanes(self, **criteria: Any) -> list[Aeroplane]:
        result = list(self._items)
        country = criteria.get("country")
        if country:
            result = [
                item
                for item in result
                if item.origin_country.casefold() == str(country).casefold()
            ]
        callsign = criteria.get("callsign")
        if callsign:
            result = [item for item in result if callsign.casefold() in item.callsign.casefold()]
        min_altitude = criteria.get("min_altitude")
        if min_altitude is not None:
            result = [item for item in result if item.altitude >= float(min_altitude)]
        return result

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        self._items = [item for item in self._items if item.icao24 != aeroplane.icao24]
        self._save()
