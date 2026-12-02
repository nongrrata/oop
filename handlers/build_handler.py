from handlers.handler import Handler
from commands.build_command import BuildCommand
import logging

class BuildHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)
    
    def handle(self, cmd: str) -> str:
        if cmd.startswith("build"):
            valid = True
            parts = cmd.split()
            try:
                building_type = parts[1]
                if parts[2] != "at":
                    valid = False
                pos_comma = parts[3].find(",")
                pos = int(parts[3][:pos_comma]), int(parts[3][pos_comma + 1:])
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для build")
                return "Ошибка. Неверные аргументы для build"
            self._logger.debug("Введена команда build")
            return BuildCommand(self._facade, building_type, pos).execute()
        return super().handle(cmd)