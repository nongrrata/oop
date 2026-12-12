from game_logging import ILogger, NullLogger
from units.unit import Unit

class CombatSystem:
    def __init__(self, logger: ILogger | None = None):
        self._game_logger: ILogger = logger if logger is not None else NullLogger()

    def calculate_damage(self, attacker: Unit, target: Unit):
        attacker_damage = attacker.attack
        actual = target.take_damage(attacker_damage)
        self._game_logger.info("COMBAT", f"юнит {attacker.id} -> юнит {target.id}: урон {actual}, hp цели {target.health}/{target.max_health}")
        if target.health == 0:
            self._game_logger.alert("COMBAT", f"юнит {target.id} ({target.get_type()}) уничтожен юнитом {attacker.id}")