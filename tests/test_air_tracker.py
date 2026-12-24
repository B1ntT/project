from pathlib import Path

import pytest

from src.api import ExternalAPIError, OpenSkyAPI
from src.main import collect, top_by_altitude
from src.models import Aeroplane
from src.storage import JSONSaver


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.urls = []

    def get(self, url, **kwargs):
        self.urls.append(url)
        return self.responses.pop(0)


def sample_state() -> list:
    return [
        "abc123",
        "UAL1621",
        "United States",
        1640995200,
        1640995200,
        -3.7,
        40.4,
        10203.18,
        False,
        268.79,
    ]


def test_bounding_box() -> None:
    session = FakeSession([FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}])])
    api = OpenSkyAPI(session=session)
    assert api.get_bounding_box("Spain") == (1.0, 2.0, 3.0, 4.0)
    assert session.urls == ["https://nominatim.openstreetmap.org/search"]


def test_aeroplanes_loading() -> None:
    session = FakeSession(
        [
            FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}]),
            FakeResponse({"states": [sample_state()]}),
        ]
    )
    api = OpenSkyAPI(session=session)
    assert api.get_aeroplanes("Spain") == [sample_state()]
    assert "opensky-network.org" in session.urls[1]


def test_api_errors() -> None:
    class BrokenSession:
        def get(self, url, **kwargs):
            raise RuntimeError("network")

    with pytest.raises(ExternalAPIError):
        OpenSkyAPI(session=BrokenSession()).get_bounding_box("Spain")


def test_model_validation() -> None:
    with pytest.raises(ValueError):
        Aeroplane("", "A", "Country", 1, 1)
    with pytest.raises(ValueError):
        Aeroplane("a", "A", "Country", -1, 1)
    with pytest.raises(ValueError):
        Aeroplane("a", "A", "Country", 1, -1)


def test_model_comparison_and_cast() -> None:
    low = Aeroplane("a", "A", "Country", 100, 1000)
    high = Aeroplane("b", "B", "Country", 100, 2000)
    fast = Aeroplane("c", "C", "Country", 200, 500)
    assert low < high
    assert low < fast
    assert high.compare_altitude(low) is False
    assert low.to_dict()["icao24"] == "a"
    objects = Aeroplane.cast_to_object_list([sample_state(), ["bad"]])
    assert len(objects) == 1
    assert objects[0].callsign == "UAL1621"


def test_json_storage(tmp_path: Path) -> None:
    path = tmp_path / "planes.json"
    saver = JSONSaver(path)
    plane = Aeroplane("a", "A", "Spain", 100, 1000)
    other = Aeroplane("b", "B", "France", 200, 2000)
    saver.add_aeroplane(plane)
    saver.add_aeroplane(other)
    assert len(saver.get_aeroplanes()) == 2
    assert saver.get_aeroplanes(country="spain") == [plane]
    assert saver.get_aeroplanes(min_altitude=1500) == [other]
    saver.delete_aeroplane(plane)
    assert saver.get_aeroplanes() == [other]
    assert JSONSaver(path).get_aeroplanes() == [other]


def test_collect_and_top(tmp_path: Path) -> None:
    class FakeAPI:
        def get_aeroplanes(self, country: str) -> list[list]:
            return [
                sample_state(),
                ["def456", "BAW1", "United Kingdom", 0, 0, 0, 0, 12000, False, 300],
            ]

    output = tmp_path / "planes.json"
    planes = collect(FakeAPI(), "Spain", str(output))
    assert len(planes) == 2
    assert top_by_altitude(planes, 1)[0].callsign == "BAW1"
    assert output.exists()


def test_malformed_bounding_box() -> None:
    for payload in (
        [],
        [{}],
        [{"boundingbox": []}],
        [{"boundingbox": ["1", "2", "3"]}],
        [{"boundingbox": ["1", "2", "3", "bad"]}],
        "bad",
        {"boundingbox": ["1", "2", "3", "4"]},
    ):
        session = FakeSession([FakeResponse(payload)])
        with pytest.raises(ExternalAPIError):
            OpenSkyAPI(session=session).get_bounding_box("Spain")


def test_malformed_opensky_response() -> None:
    session = FakeSession(
        [
            FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}]),
            FakeResponse(["bad"]),
        ]
    )
    with pytest.raises(ExternalAPIError):
        OpenSkyAPI(session=session).get_aeroplanes("Spain")
    session = FakeSession(
        [
            FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}]),
            FakeResponse({"states": "bad"}),
        ]
    )
    with pytest.raises(ExternalAPIError):
        OpenSkyAPI(session=session).get_aeroplanes("Spain")
    session = FakeSession(
        [
            FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}]),
            FakeResponse({"states": [sample_state(), "junk", None]}),
        ]
    )
    assert OpenSkyAPI(session=session).get_aeroplanes("Spain") == [sample_state()]
    session = FakeSession(
        [
            FakeResponse([{"boundingbox": ["1", "2", "3", "4"]}]),
            FakeResponse({"states": None}),
        ]
    )
    assert OpenSkyAPI(session=session).get_aeroplanes("Spain") == []


def test_cast_to_object_list_skips_invalid_rows() -> None:
    states = [
        sample_state(),
        ["bad"],
        ["x", "A", "Country", 0, 0, 0, 0, 1000, False, "abc"],
        ["y", "B", "Country", 0, 0, 0, 0, -10, False, 100],
        [None, "C", "Country", 0, 0, 0, 0, 100, False, 100],
        ["z", "D", "Country", 0, 0, 0, 0, float("nan"), False, 100],
    ]
    objects = Aeroplane.cast_to_object_list(states)
    assert len(objects) == 1
    assert objects[0].callsign == "UAL1621"
    assert Aeroplane.cast_to_object_list("bad") == []  # type: ignore[arg-type]
