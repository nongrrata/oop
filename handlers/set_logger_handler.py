from handlers.handler import Handler
from commands.set_logger_command import SetLoggerCommand
import logging

class SetLoggerHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("set_logger"):
            parts = cmd.split()
            if parts[0] != "set_logger" or len(parts) not in (2, 3):
                self._logger.error("Ошибка. Неверные аргументы для set_logger")
                return "Ошибка. Неверные аргументы для set_logger"
            path = parts[2] if len(parts) == 3 else None
            self._logger.debug("Введена команда set_logger")
            return SetLoggerCommand(self._facade, parts[1], path).execute()
        return super().handle(cmd)
