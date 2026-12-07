import json

import pytest

from src.utils import read_json_file


def test_read_json_file_returns_list(tmp_path) -> None:
    path = tmp_path / "operations.json"
    path.write_text(
        json.dumps([{"id": 1, "state": "EXECUTED"}]),
        encoding="utf-8",
    )
    assert read_json_file(path) == [{"id": 1, "state": "EXECUTED"}]


@pytest.mark.parametrize("content", ["", "{}", "null", '{"id": 1}'])
def test_read_json_file_returns_empty_for_non_list(
    tmp_path, content: str
) -> None:
    path = tmp_path / "operations.json"
    path.write_text(content, encoding="utf-8")
    assert read_json_file(path) == []


def test_read_json_file_returns_empty_when_missing(tmp_path) -> None:
    assert read_json_file(tmp_path / "missing.json") == []


def test_read_json_file_ignores_non_dict_items(tmp_path) -> None:
    path = tmp_path / "operations.json"
    path.write_text(json.dumps([{"id": 1}, "bad", 3]), encoding="utf-8")
    assert read_json_file(path) == [{"id": 1}]
