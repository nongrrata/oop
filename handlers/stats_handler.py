from handlers.handler import Handler
from commands.stats_command import StatsCommand
import logging

class StatsHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)
    
    def handle(self, cmd: str) -> str:
        if cmd.startswith("stats"):
            valid = True
            parts = cmd.split()
            if parts[0] == "stats" and len(parts) == 1:
                scope = "all"
            elif len(parts) == 2:
                scope = parts[1]
            else:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для stats")
                return "Ошибка. Неверные аргументы для stats"
            self._logger.debug("Введена команда stats")
            return StatsCommand(self._facade, scope).execute()
        return super().handle(cmd)