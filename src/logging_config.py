import logging
from pathlib import Path

LOG_DIR = Path("logs")


def get_logger(name: str) -> logging.Logger:
    """Создаёт логгер модуля с записью в logs/<name>.log."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    LOG_DIR.mkdir(exist_ok=True)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    handler = logging.FileHandler(
        LOG_DIR / f"{name}.log",
        encoding="utf-8",
    )
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s %(name)s %(levelname)s %(message)s"
        )
    )
    logger.addHandler(handler)
    return logger
