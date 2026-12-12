import csv
import io
import json
from game_logging.interfaces import ILogFormatter
from game_logging.log_event import LogEvent

class TextFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        return f"[{event.timestamp}] [{event.level.value}] [{event.source}] {event.message}"

class JsonFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        return json.dumps(
            {
                "timestamp": event.timestamp,
                "level": event.level.value,
                "source": event.source,
                "message": event.message,
            },
            ensure_ascii=False,
        )

class CsvFormatter(ILogFormatter):
    @staticmethod
    def _clean(value: str) -> str:
        return value.replace(";", " ").replace("\r", " ").replace("\n", " ")

    def format(self, event: LogEvent) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=";", lineterminator="")
        writer.writerow([
            event.timestamp,
            event.level.value,
            self._clean(event.source),
            self._clean(event.message),
        ])
        return buffer.getvalue()

_FORMATTERS = {
    "text": TextFormatter,
    "json": JsonFormatter,
    "csv": CsvFormatter,
}

def create_formatter(kind: str) -> ILogFormatter:
    try:
        return _FORMATTERS[kind.strip().lower()]()
    except KeyError:
        raise ValueError(f"Неизвестный формат '{kind}'. Доступно: text, json, csv") from None
