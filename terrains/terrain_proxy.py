from terrains.terrain import Terrain
from units.unit import Unit
from units.unit_type_info import UnitType
from resources_types import Resources
from game_logging import ILogger

class TerrainProxy(Terrain):
    def __init__(self, real_terrain: Terrain):
        self._real_terrain = real_terrain
        self._cache: dict[tuple[str, Unit], float] = {}

    def set_logger(self, logger: ILogger):
        self._real_terrain.set_logger(logger)

    @property
    def real_terrain(self) -> Terrain: return self._real_terrain

    @property
    def resource(self) -> Resources: return self._real_terrain.resource

    @property
    def is_empty(self) -> bool: return self._real_terrain.is_empty()

    def spend_resource(self) -> int:
        return self._real_terrain.spend_resource()

    def is_passable(self, unit_type: str):
        result = self._real_terrain.is_passable(unit_type)
        return result

    def get_speed_modifier(self, unit_type):
        key = ("speed", unit_type)
        if key in self._cache:
            return self._cache[key]
        value = self._real_terrain.get_speed_modifier(unit_type)
        self._cache[key] = value
        return value

    def get_armor_bonus(self, unit_type):
        base = self._real_terrain.get_armor_bonus(unit_type)
        extra = 0.0
        if unit_type is UnitType.INFANTRY:
            extra += 0.25
        result = base + extra
        return result

    def get_resource(self, resource: Resources):
        if self._real_terrain.resource is resource:
            return self._real_terrain.spend_resource()

    def clone(self) -> "TerrainProxy":
        return TerrainProxy(self._real_terrain.clone())

    def symbol(self):
        return self._real_terrain.symbol()