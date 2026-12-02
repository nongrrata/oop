from handlers.handler import Handler
from commands.create_unit_command import CreateUnitCommand
import logging

class CreateHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("create unit"):
            valid = True
            parts = cmd.split()
            try:
                unit_type = parts[2]
                if parts[3] != "at":
                    valid = False
                pos_comma = parts[4].find(",")
                pos = int(parts[4][:pos_comma]), int(parts[4][pos_comma + 1:])
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка: неверные аргументы для create unit")
                return "Ошибка. неверные аргументы для create unit"
            self._logger.debug("Введена команда create unit")
            return CreateUnitCommand(self._facade, unit_type, pos).execute()
        return super().handle(cmd)