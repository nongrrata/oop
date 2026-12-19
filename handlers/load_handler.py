from handlers.handler import Handler
from commands.load_command import LoadCommand
import logging

class LoadHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        parts = cmd.split(maxsplit=1)
        if parts and parts[0] == "load":
            if len(parts) != 2:
                self._logger.error("Ошибка. Неверные аргументы для load")
                return "Ошибка. Неверные аргументы для load (load <файл>)"
            self._logger.debug("Введена команда load")
            return LoadCommand(self._facade, parts[1].strip()).execute()
        return super().handle(cmd)
