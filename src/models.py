"""Модель самолета."""

import math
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
        if not math.isfinite(self.velocity) or not math.isfinite(self.altitude):
            raise ValueError("Скорость и высота должны быть конечными числами")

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
        if not isinstance(states, (list, tuple)):
            return []
        result = []
        for state in states:
            if not isinstance(state, (list, tuple)) or len(state) < 10:
                continue
            icao24 = str(state[0] or "").strip()
            if not icao24:
                continue
            callsign = str(state[1] or "").strip() or icao24
            origin_country = str(state[2] or "Unknown").strip() or "Unknown"
            altitude = (
                state[7] if state[7] is not None else (state[13] if len(state) > 13 else None)
            )
            try:
                velocity = float(state[9] or 0.0)
                altitude_value = float(altitude or 0.0)
            except (TypeError, ValueError):
                continue
            if (
                not math.isfinite(velocity)
                or not math.isfinite(altitude_value)
                or velocity < 0
                or altitude_value < 0
            ):
                continue
            try:
                aeroplane = cls(
                    icao24=icao24,
                    callsign=callsign,
                    origin_country=origin_country,
                    velocity=velocity,
                    altitude=altitude_value,
                    on_ground=bool(state[8]),
                )
            except (TypeError, ValueError):
                continue
            result.append(aeroplane)
        return result
