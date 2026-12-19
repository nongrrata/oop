from abc import ABC, abstractmethod
from units.unit_type_info import UnitType
from copy import copy
from resources_types import Resources
from game_logging import ILogger, NullLogger

class Terrain(ABC):
    _game_logger: ILogger = NullLogger()

    def __init__(self, resource_amount: int, resource: Resources | None):
        self._resource = resource
        self._resource_amount = resource_amount

    def set_logger(self, logger: ILogger):
        self._game_logger = logger

    @property
    def resource(self) -> Resources | None: return self._resource

    @property
    def resource_amount(self) -> int: return self._resource_amount

    def restore_resource_amount(self, amount: int):
        self._resource_amount = amount

    def is_empty(self) -> bool:
        return self._resource_amount == 0

    def spend_resource(self) -> int:
        amount = 25
        if self.resource is not None and not self.is_empty():
            self._resource_amount -= amount 
            self._game_logger.info("ENV", f"{type(self).__name__}: добыто {amount} {self.resource.value}, осталось {self._resource_amount}")
        return amount

    @abstractmethod
    def is_passable(self, unit_type: str) -> bool:
        pass

    @abstractmethod
    def get_speed_modifier(self, unit_type: UnitType) -> float:
        pass

    @abstractmethod
    def get_armor_bonus(self, unit_type: UnitType) -> float:
        pass

    @abstractmethod
    def symbol(self) -> str:
        pass

    def clone(self) -> "Terrain":
        return copy(self)

class Plains(Terrain):
    def __init__(self):
        super().__init__(0, None)

    def is_passable(self, unit_type):
        return True

    def get_speed_modifier(self, unit_type):
        return 1.0

    def get_armor_bonus(self, unit_type):
        return 1.0

    def symbol(self):
        return "#"

class Forest(Terrain):
    def __init__(self):
        super().__init__(100, Resources.WOOD)

    def is_passable(self, unit_type):
        return unit_type != "cataphract" and unit_type != "horse_archer" and unit_type != "heavy_archer"

    def get_speed_modifier(self, unit_type):
        return 0.5

    def get_armor_bonus(self, unit_type):
        return 1.5

    def symbol(self):
        return "*"

class Hill(Terrain):
    def __init__(self):
        super().__init__(100, Resources.METAL)

    def is_passable(self, unit_type):
        return True

    def get_speed_modifier(self, unit_type):
        return 0.6

    def get_armor_bonus(self, unit_type):
        return 0.75

    def symbol(self):
        return "^"

class Pathway(Terrain):
    def __init__(self):
        super().__init__(0, None)

    def is_passable(self, unit_type):
        return True

    def get_speed_modifier(self, unit_type):
        return 2.0

    def get_armor_bonus(self, unit_type):
        return 1.0

    def symbol(self):
        return "||"