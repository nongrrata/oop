from units.unit import Unit
from units_factory import UnitFactory

class UnitManager:
    def __init__(self):
        self._units: dict[int, Unit] = {}
        self._factory = UnitFactory()

    @property
    def units(self) -> dict[int, Unit]: return self._units

    def create_unit(self, unit_type: str, pos: tuple[int, int]) -> Unit:
        unit = self._factory.create_unit(unit_type, pos[0], pos[1])
        self._units[unit.id] = unit
        return unit

    def add_unit(self, unit: Unit):
        self._units[unit.id] = unit

    def get_unit_by_id(self, id: int) -> Unit:
        if id not in self._units:
            raise RuntimeError(f"Юнита с id: {id} нет")
        return self._units[id]

    def move_unit(self, unit_id: int, pos: tuple[int, int]):
        unit = self.get_unit_by_id(unit_id)
        unit.move(pos)

    def remove_unit(self, unit_id: int) -> Unit:
        unit = self.get_unit_by_id(unit_id)
        self._units.pop(unit_id)
        return unit