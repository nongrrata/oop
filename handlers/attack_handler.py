from handlers.handler import Handler
from commands.attack_command import AttackCommand
import logging

class AttackHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("attack unit"):
            valid = True
            parts = cmd.split()
            try:
                attacker_id = int(parts[2])
                if parts[3] != "target":
                    valid = False
                target_id = int(parts[4])
            except Exception:
                valid = False
            if not valid:
                self._logger.error("Ошибка. Неверные аргументы для attack")
                return "Ошибка. Неверные аргументы для attack"
            self._logger.debug("Введена команда attack")
            return AttackCommand(self._facade, attacker_id, target_id).execute()
        return super().handle(cmd)