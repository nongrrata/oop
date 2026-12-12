from dataclasses import dataclass
from datetime import datetime
from enum import Enum

class LogLevel(Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    ALERT = "ALERT"
    ERROR = "ERROR"

@dataclass(frozen=True)
class LogEvent:
    timestamp: str
    level: LogLevel
    source: str
    message: str

    @staticmethod
    def get_current_timestamp() -> str:
        return datetime.now().isoformat(timespec="seconds")

    @classmethod
    def create(cls, level: LogLevel, source: str, message: str) -> "LogEvent":
        return cls(cls.get_current_timestamp(), level, source, message)
