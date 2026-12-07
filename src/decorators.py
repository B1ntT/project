import functools
from typing import Callable, Optional


def log(filename: Optional[str] = None) -> Callable:
    """Логирует результат функции в файл или консоль."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            try:
                result = func(*args, **kwargs)
            except Exception as error:
                message = (
                    f"{func.__name__} error: {error}. "
                    f"Inputs: {args}, {kwargs}"
                )
                _write(message, filename)
                raise
            _write(f"{func.__name__} ok", filename)
            return result

        return wrapper

    return decorator


def _write(message: str, filename: Optional[str]) -> None:
    if filename:
        with open(filename, "a", encoding="utf-8") as file:
            file.write(message + "\n")
    else:
        print(message)
