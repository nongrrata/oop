from abc import ABC, abstractmethod
from units.unit import Unit
from units.unit_type_info import UnitType
from strategies import InteractionStrategy, AttackBoostStrategy, HealthRestoreStrategy
from copy import copy
from game_logging import ILogger, NullLogger

class NeutralObject(ABC):
    _game_logger: ILogger = NullLogger()

    def __init__(self, strategy: "InteractionStrategy" = None):
        self._strategy = strategy

    def set_logger(self, logger: ILogger):
        self._game_logger = logger

    def _log_interaction(self, unit: Unit):
        self._game_logger.info("ENV", f"{type(self).__name__} '{self.symbol()}' применён к юниту {unit.id} (hp {unit.health}/{unit.max_health}, attack {unit.attack})")

    def __str__(self) -> str:
        return f"{type(self).__name__}(symbol={self.symbol()})"

    @abstractmethod
    def interact(self, unit: Unit):
        pass

    def clone(self) -> "NeutralObject":
        return copy(self)

    @abstractmethod
    def symbol(self) -> str:
        pass

class TreasureChest(NeutralObject):
    def __radd__(self, unit):
        self._strategy.apply(unit)
        return unit

    def interact(self, unit):
        result = unit + self
        self._log_interaction(unit)
        return result

    def symbol(self):
        return "$"

class Trap(NeutralObject):
    def __rsub__(self, unit):
        self._strategy.apply(unit)
        return unit

    def interact(self, unit):
        result = unit - self
        self._log_interaction(unit)
        return result

    def symbol(self):
        return "_"

class Altar(NeutralObject):
    def __init__(self):
        self._strategies = {
            UnitType.INFANTRY: AttackBoostStrategy(),
            UnitType.ARCHER: HealthRestoreStrategy(),
            UnitType.CAVALRY: HealthRestoreStrategy(),
        }

    def __rmul__(self, unit: Unit):
        self._strategy: InteractionStrategy = self._strategies.get(unit.unit_type)
        self._strategy.apply(unit)
        return unit

    def interact(self, unit):
        result = unit * self
        self._log_interaction(unit)
        return result

    def symbol(self):
        return "&"

class EnergySource(NeutralObject):
    def __rtruediv__(self, unit):
        self._strategy.apply(unit)
        return unit

    def interact(self, unit):
        result = unit / self
        self._log_interaction(unit)
        return result

    def symbol(self):
        return "+"