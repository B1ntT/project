"""Модель самолета."""

from dataclasses import asdict, dataclass
from functools import total_ordering
from typing import Any


@total_ordering
@dataclass(frozen=True)
class Aeroplane:
    """Самолет с основными параметрами полета."""

    icao24: str
    callsign: str
    origin_country: str
    velocity: float
    altitude: float
    on_ground: bool = False

    def __post_init__(self) -> None:
        if not self.icao24.strip():
            raise ValueError("icao24 не может быть пустым")
        if not self.origin_country.strip():
            raise ValueError("Страна регистрации не может быть пустой")
        if self.velocity < 0:
            raise ValueError("Скорость не может быть отрицательной")
        if self.altitude < 0:
            raise ValueError("Высота не может быть отрицательной")

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return (self.velocity, self.altitude) < (other.velocity, other.altitude)

    def compare_altitude(self, other: "Aeroplane") -> bool:
        """Сравнивает самолеты по высоте."""
        return self.altitude < other.altitude

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def cast_to_object_list(cls, states: list[list[Any]]) -> list["Aeroplane"]:
        result = []
        for state in states:
            if len(state) < 10:
                continue
            callsign = str(state[1] or "").strip() or str(state[0])
            altitude = (
                state[7] if state[7] is not None else (state[13] if len(state) > 13 else None)
            )
            result.append(
                cls(
                    icao24=str(state[0]),
                    callsign=callsign,
                    origin_country=str(state[2] or "Unknown"),
                    velocity=float(state[9] or 0.0),
                    altitude=float(altitude or 0.0),
                    on_ground=bool(state[8]),
                )
            )
        return result
