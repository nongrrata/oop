from handlers.handler import Handler
from commands.heal_command import HealCommand
import logging

class HealHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("heal"):
            valid = True
            parts = cmd.split()
            if parts[1] == "unit":
                try:
                    healler_id = int(parts[2])
                    if parts[3] != "target":
                        valid = False
                    target_id = int(parts[4])
                except Exception:
                    valid = False
                if not valid:
                    self._logger.error("Ошибка. Неверные аргументы для heal")
                    return "Ошибка. Неверные аргументы для heal"
                self._logger.debug("Введена команда heal")
                return HealCommand(self._facade, healler_id, target_id).execute()
            elif parts[1] == "target":
                try:
                    target_id = int(parts[2])
                except Exception:
                    valid = False
                if not valid:
                    self._logger.error("Ошибка. Неверные аргументы для heal")
                    return "Ошибка. Неверные аргументы для heal"
                self._logger.debug("Введена команда heal")
                return HealCommand(self._facade, None, target_id).execute()
        return super().handle(cmd)