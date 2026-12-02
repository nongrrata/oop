from handlers.handler import Handler
from commands.produce_unit_command import ProduceUnitCommand
import logging

class ProduceHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("produce"):
            valid = True
            parts = cmd.split()
            try:
                unit_type = parts[1]
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для produce")
                return "Ошибка. Неверные аргументы для produce"
            self._logger.debug("Введена команда produce")
            return ProduceUnitCommand(self._facade, unit_type).execute()
        return super().handle(cmd)