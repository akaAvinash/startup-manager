"""File + console logging for startup runs.

A startup script's console is often invisible (launched at login, or a
--windowed compiled exe), so the log file is the real source of truth -
this is why logging exists at all here, not just a print statement.
"""
import logging
from datetime import datetime
from pathlib import Path


def setup_logging(log_dir: Path) -> logging.Logger:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"startup_{datetime.now():%Y-%m-%d}.log"

    logger = logging.getLogger("startup_manager")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%H:%M:%S")

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)
    logger.addHandler(console_handler)

    return logger
