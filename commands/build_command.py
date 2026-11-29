from command import Command
from buildings.building import BuildingType

class BuildCommand(Command):
    def __init__(self, building_type: BuildingType, pos: tuple[int, int]):
        self._building_type = building_type
        self._pos = pos

    def execute(self):
        self._mediator.build(self._building_type, self._pos)