from buildings.building import BuildingType, Building
from units.unit import Unit

class Hospital(Building):
    def __init__(self, health, position):
        super().__init__(BuildingType.HOSPITAL, health, position)

    def update(self):
        self._build_progress += 0.25

    def produce(self, unit: Unit):
        if not self.is_completed():
            return False
        unit.heal()

    def symbol(self):
        if not self.is_completed():
            return "%"
        return "H"