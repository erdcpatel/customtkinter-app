import logging
import sys
from typing import Callable, List


class UILogHandler(logging.Handler):
    """A logging handler that dispatches log records to registered UI callbacks."""

    def __init__(self):
        super().__init__()
        self.callbacks: List[Callable[[str, str, str], None]] = []

    def add_callback(self, callback: Callable[[str, str, str], None]) -> None:
        if callback not in self.callbacks:
            self.callbacks.append(callback)

    def remove_callback(self, callback: Callable[[str, str, str], None]) -> None:
        if callback in self.callbacks:
            self.callbacks.remove(callback)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            level = record.levelname
            timestamp = self.formatter.formatTime(record) if self.formatter else ""
            for cb in self.callbacks:
                try:
                    cb(level, timestamp, msg)
                except Exception:
                    pass
        except Exception:
            self.handleError(record)


_ui_handler = UILogHandler()
_logger_initialized = False


def setup_logger(log_level: str = "INFO") -> logging.Logger:
    """Setup and return the main application logger."""
    global _logger_initialized
    logger = logging.getLogger("customtkinter_app")

    if not _logger_initialized:
        logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

        # Formatter
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
            datefmt="%H:%M:%S"
        )

        # Console Stream Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # UI Log Handler
        _ui_handler.setFormatter(formatter)
        logger.addHandler(_ui_handler)

        _logger_initialized = True

    return logger


def get_logger(name: str = "customtkinter_app") -> logging.Logger:
    """Get a child or root logger."""
    return logging.getLogger(name)


def subscribe_ui_logs(callback: Callable[[str, str, str], None]) -> None:
    """Register a UI listener callback for log records (level, timestamp, formatted_msg)."""
    _ui_handler.add_callback(callback)


def unsubscribe_ui_logs(callback: Callable[[str, str, str], None]) -> None:
    """Unregister a UI listener callback."""
    _ui_handler.remove_callback(callback)
