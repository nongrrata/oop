from abc import ABC, abstractmethod
from units.unit import Unit
from units.unit_type_info import UnitTypeInfo

class Archer(Unit, ABC):
    pass

class MedicArcher(Archer):
    def __init__(self, info: UnitTypeInfo, x, y):
        super().__init__(info, x, y)
        self._can_heal = True

    @property
    def heal_flag(self) -> bool: return self._can_heal

    def restore_heal_flag(self, value: bool):
        self._can_heal = value

    def can_heal(self) -> bool:
        self._can_heal = False
        return not self._can_heal

    def get_type(self):
        return "medic_archer"

    def symbol(self) -> str:
        return "MA"

class HeavyArcher(Archer):
    def __init__(self, info: UnitTypeInfo, x, y):
        super().__init__(info, x, y)

    def get_type(self):
        return "heavy_archer"

    def symbol(self) -> str:
        return "HA"