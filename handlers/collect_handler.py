from handlers.handler import Handler
from commands.collect_resourse_command import CollectResourseCommand
import logging

class CollectHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("collect unit"):
            valid = True
            parts = cmd.split()
            try:
                unit_id = int(parts[2])
                resource = parts[3]
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для collect")
                return "Ошибка. Неверные аргументы для collect"
            self._logger.debug("Введена команда collect")
            return CollectResourseCommand(self._facade, unit_id, resource).execute()
        return super().handle(cmd)