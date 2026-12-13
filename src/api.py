"""Работа с API OpenStreetMap Nominatim и OpenSky Network."""

from abc import ABC, abstractmethod
from typing import Any, Protocol

import requests


class ExternalAPIError(RuntimeError):
    """Ошибка внешнего API."""


class ResponseProtocol(Protocol):
    def raise_for_status(self) -> None: ...

    def json(self) -> Any: ...


class Requester(Protocol):
    def get(self, url: str, **kwargs: Any) -> ResponseProtocol: ...


class AeroplaneAPI(ABC):
    """Абстрактный клиент для источников данных о самолетах."""

    @abstractmethod
    def get_bounding_box(self, country: str) -> tuple[float, float, float, float]:
        """Возвращает south, north, west, east для страны."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        """Возвращает состояния самолетов над страной."""


class OpenSkyAPI(AeroplaneAPI):
    """Клиент Nominatim и OpenSky Network."""

    def __init__(
        self,
        session: Requester | None = None,
        timeout: int = 20,
    ) -> None:
        self.session = session or requests.Session()
        self.timeout = timeout
        self.headers = {"User-Agent": "bank-operations-coursework/1.0"}

    def get_bounding_box(self, country: str) -> tuple[float, float, float, float]:
        try:
            response = self.session.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": country, "format": "json", "limit": "1"},
                headers=self.headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
        except Exception as error:
            raise ExternalAPIError(f"Не удалось получить координаты страны: {error}") from error
        if not data:
            raise ExternalAPIError(f"Страна не найдена: {country}")
        south, north, west, east = (float(value) for value in data[0]["boundingbox"])
        return south, north, west, east

    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        south, north, west, east = self.get_bounding_box(country)
        try:
            response = self.session.get(
                "https://opensky-network.org/api/states/all",
                params={
                    "lamin": str(south),
                    "lamax": str(north),
                    "lomin": str(west),
                    "lomax": str(east),
                },
                headers=self.headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
        except Exception as error:
            raise ExternalAPIError(f"Не удалось получить самолеты: {error}") from error
        return list(data.get("states") or [])
