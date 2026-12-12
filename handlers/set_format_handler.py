from handlers.handler import Handler
from commands.set_format_command import SetFormatCommand
import logging

class SetFormatHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("set_format"):
            parts = cmd.split()
            if parts[0] != "set_format" or len(parts) != 2:
                self._logger.error("Ошибка. Неверные аргументы для set_format")
                return "Ошибка. Неверные аргументы для set_format"
            self._logger.debug("Введена команда set_format")
            return SetFormatCommand(self._facade, parts[1]).execute()
        return super().handle(cmd)
