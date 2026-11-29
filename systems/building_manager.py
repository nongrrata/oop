from buildings.building import Building, BuildingType
from building_factory import BuildingFactory
from game_mediator import GameMediator
from units.unit import Unit

class BuildingManager:
    def __init__(self, mediator: GameMediator):
        self._buildings: dict[int, Building] = {}
        self._factory = BuildingFactory()
        self._mediator = mediator

    @property
    def buildings(self) -> dict[int, Building]: return self._buildings

    def build_building(self, type: BuildingType, pos: tuple[int, int]) -> Building:
        building = self._factory.build(type, pos)
        self._buildings[building.id] = building
        return building

    def remove_building(self, building_id: int):
        building = self.get_building_by_id(building_id)
        return self._buildings.pop(building)

    def get_building_by_id(self, id: int) -> Building:
        if id not in self._buildings:
            raise RuntimeError(f"Здания с id: {id} нет")
        return self._buildings[id]

    def start_research(self) -> Building:
        for building in self._buildings.values():
            if building.building_type is BuildingType.LABORATORY:
                break
        building.produce()
        return building

    def get_barracks(self) -> Building:
        for building in self._buildings.values():
            if building.building_type is BuildingType.BARRACKS:
                return building

    def produce_unit(self, unit_type: str) -> Unit:
        building = self.get_barracks()
        return building.produce(unit_type)