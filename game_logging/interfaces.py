from abc import ABC, abstractmethod
from game_logging.log_event import LogEvent, LogLevel

class ILogFormatter(ABC):
    @abstractmethod
    def format(self, event: LogEvent) -> str:
        pass

class ILogger(ABC):
    @abstractmethod
    def log(self, event: LogEvent) -> None:
        pass

    @abstractmethod
    def set_formatter(self, formatter: ILogFormatter) -> None:
        pass

    def close(self) -> None:
        """Освобождает ресурсы логгера. По умолчанию ресурсов нет."""

    def debug(self, source: str, message: str) -> None:
        self.log(LogEvent.create(LogLevel.DEBUG, source, message))

    def info(self, source: str, message: str) -> None:
        self.log(LogEvent.create(LogLevel.INFO, source, message))

    def alert(self, source: str, message: str) -> None:
        self.log(LogEvent.create(LogLevel.ALERT, source, message))

    def error(self, source: str, message: str) -> None:
        self.log(LogEvent.create(LogLevel.ERROR, source, message))

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self
