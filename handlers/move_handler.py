from handlers.handler import Handler
from commands.move_unit_command import MoveUnitCommand
import logging

class MoveHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("move unit"):
            valid = True
            parts = cmd.split()
            try:
                unit_id = int(parts[2])
                if parts[3] != "to":
                    valid = False
                pos_comma = parts[4].find(",")
                pos = int(parts[4][:pos_comma]), int(parts[4][pos_comma + 1:])
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные арументы для move unit")
                return "Ошибка. Неверные арументы для move unit"
            self._logger.debug("Введена команда move unit")
            return MoveUnitCommand(self._facade, unit_id, pos).execute()
        return super().handle(cmd)