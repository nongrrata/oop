from handlers.handler import Handler
from commands.distribute_resourses_command import DistributeResoursesCommand
import logging

class DistributeHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)
    
    def handle(self, cmd: str) -> str:
        if cmd.startswith("distribute"):
            valid = True
            parts = cmd.split()
            try:
                res = parts[1]
                if parts[2] != "to":
                    valid = False
                building_id = int(parts[3])
                amount = int(parts[4])
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для distribute")
                return "Ошибка. Неверные аргументы для distribute"
            self._logger.debug("Введена команда distribute")
            return DistributeResoursesCommand(self._facade, res, amount, building_id).execute()
        return super().handle(cmd)