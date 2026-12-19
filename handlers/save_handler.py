from handlers.handler import Handler
from commands.save_command import SaveCommand
import logging

class SaveHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        parts = cmd.split(maxsplit=1)
        if parts and parts[0] == "save":
            if len(parts) != 2:
                self._logger.error("Ошибка. Неверные аргументы для save")
                return "Ошибка. Неверные аргументы для save (save <файл>)"
            self._logger.debug("Введена команда save")
            return SaveCommand(self._facade, parts[1].strip()).execute()
        return super().handle(cmd)
