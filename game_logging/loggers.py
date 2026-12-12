from game_logging.formatters import TextFormatter
from game_logging.interfaces import ILogFormatter, ILogger
from game_logging.log_event import LogEvent
from game_logging.terminal import TerminalWindow

class NullLogger(ILogger):
    def log(self, event: LogEvent) -> None:
        pass

    def set_formatter(self, formatter: ILogFormatter) -> None:
        pass

class ConsoleLogger(ILogger):
    def __init__(self, formatter: ILogFormatter | None = None, window=None):
        self._formatter = formatter if formatter is not None else TextFormatter()
        self._window = window if window is not None else TerminalWindow()
        self._alive = True

    def set_formatter(self, formatter: ILogFormatter) -> None:
        self._formatter = formatter

    def log(self, event: LogEvent) -> None:
        if not self._alive:
            return
        try:
            print(self._formatter.format(event), file=self._window.stream, flush=True)
        except BlockingIOError:
            pass
        except (BrokenPipeError, ValueError, OSError):
            self._alive = False

    def close(self) -> None:
        self._alive = False
        self._window.close()

class FileLogger(ILogger):
    def __init__(self, path: str, formatter: ILogFormatter | None = None):
        self._path = path
        self._formatter = formatter if formatter is not None else TextFormatter()
        with open(self._path, "a", encoding="utf-8"):
            pass

    def set_formatter(self, formatter: ILogFormatter) -> None:
        self._formatter = formatter

    def log(self, event: LogEvent) -> None:
        line = self._formatter.format(event)
        try:
            with open(self._path, "a", encoding="utf-8") as file:
                file.write(line + "\n")
        except OSError:
            pass
