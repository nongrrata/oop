from typing import Callable
from game_logging.formatters import TextFormatter, create_formatter
from game_logging.interfaces import ILogFormatter, ILogger
from game_logging.log_event import LogEvent
from game_logging.loggers import ConsoleLogger, FileLogger, NullLogger


class LoggingProxy(ILogger):
    def __init__(self, logger: ILogger | None = None,
                 formatter: ILogFormatter | None = None,
                 console_factory: Callable[[], ILogger] = ConsoleLogger):
        self._formatter = formatter if formatter is not None else TextFormatter()
        self._current_logger = logger if logger is not None else NullLogger()
        self._current_logger.set_formatter(self._formatter)
        self._console_factory = console_factory

    @property
    def current_logger(self) -> ILogger:
        return self._current_logger

    def log(self, event: LogEvent) -> None:
        self._current_logger.log(event)

    def set_logger(self, logger: ILogger) -> None:
        logger.set_formatter(self._formatter)
        old = self._current_logger
        self._current_logger = logger
        if old is not logger:
            old.close()

    def set_formatter(self, formatter: ILogFormatter) -> None:
        self._formatter = formatter
        self._current_logger.set_formatter(formatter)

    def set_logger_from_string(self, kind: str, path: str | None = None) -> str:
        kind = kind.strip().lower()
        if kind == "null":
            self.set_logger(NullLogger())
            return "Логирование отключено"
        if kind == "console":
            self.set_logger(self._console_factory())
            return "Логирование в консоль (отдельное окно)"
        if kind == "file":
            if not path:
                raise ValueError("Для file нужен путь: set_logger file <путь>")
            self.set_logger(FileLogger(path))
            return f"Логирование в файл {path}"
        raise ValueError(f"Неизвестный логгер '{kind}'. Доступно: console, file <путь>, null")

    def set_formatter_from_string(self, kind: str) -> str:
        self.set_formatter(create_formatter(kind))
        return f"Формат лога: {kind.strip().lower()}"

    def close(self) -> None:
        self._current_logger.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()