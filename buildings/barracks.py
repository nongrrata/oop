from buildings.building import BuildingType, Building
from units_factory import UnitFactory
from units.unit import Unit

class Barracks(Building):
    def __init__(self, health, position):
        super().__init__(BuildingType.BARRACKS, health, position)
        self._factory = UnitFactory()

    def update(self):
        self._build_progress += 0.5

    def produce(self, unit_type: str) -> Unit:
        if not self.is_completed():
            return False
        unit = self._factory.create_unit(unit_type, self.position[0], self.position[1])
        return unit

    def symbol(self):
        if not self.is_completed():
            return "%"
        return "B"