import pytest

from src.decorators import log


def test_log_success_console(capsys: pytest.CaptureFixture[str]) -> None:
    @log()
    def add(first: int, second: int) -> int:
        return first + second

    assert add(1, 2) == 3
    assert capsys.readouterr().out.strip() == "add ok"


def test_log_error_console(capsys: pytest.CaptureFixture[str]) -> None:
    @log()
    def divide(first: int, second: int) -> float:
        return first / second

    with pytest.raises(ZeroDivisionError):
        divide(1, 0)
    output = capsys.readouterr().out
    assert "divide error: division by zero" in output
    assert "Inputs: (1, 0), {}" in output


def test_log_success_file(tmp_path) -> None:
    path = tmp_path / "app.log"

    @log(filename=str(path))
    def multiply(first: int, second: int) -> int:
        return first * second

    assert multiply(3, 4) == 12
    assert path.read_text(encoding="utf-8").strip() == "multiply ok"


def test_log_error_file(tmp_path) -> None:
    path = tmp_path / "app.log"

    @log(filename=str(path))
    def fail(value: int) -> None:
        raise ValueError("bad value")

    with pytest.raises(ValueError):
        fail(5)
    text = path.read_text(encoding="utf-8")
    assert "fail error: bad value" in text
    assert "Inputs: (5,), {}" in text


def test_log_keeps_function_metadata() -> None:
    @log()
    def source() -> str:
        """Возвращает строку."""
        return "ok"

    assert source.__name__ == "source"
    assert source.__doc__ == "Возвращает строку."
