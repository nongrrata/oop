from unit_factory import UnitFactory
from units.unit import Unit
from buildings.building import Building
from systems.resource_system import Resources
from game_mediator import GameMediator
import logging

class Base:
    def __init__(self, mediator: GameMediator, health: int, max_units: int, max_buildings: int, def_lvl: int, position: tuple[int, int]):
        self._health = health
        self._max_units = max_units
        self._def_lvl = def_lvl
        self._units: dict[int, Unit] = {}
        self._buildings: dict[int, Building] = {}
        self._max_buildings = max_buildings
        self._count_units = 0
        self._resources: dict[Resources, int] = {}
        self._position = position
        self._logger = logging.getLogger(__name__)
        self._factory = UnitFactory()
        self._is_disposed = False
        self._mediator = mediator

    @property
    def position(self) -> tuple[int, int]: return self._position

    def create_unit(self, kind: str, pos: tuple[int, int]) -> Unit:
        if self._is_disposed:
            self._logger.error("База удалена - создание юнита запрещено")
            return None
        if len(self._units) >= self._max_units:
            self._logger.debug("База не создала юнита (достигнуто максимальное количество)")
            return None
        x, y = pos
        unit = self._factory.create_unit(kind, x, y)
        self._units[unit.id] = unit
        unit.subscribe(self)
        self._count_units += 1
        self._logger.debug("Создан %s на клетке (%d, %d)", kind, pos[0], pos[1])
        return unit

    def create_building(self, kind: str, pos: tuple[int, int]) -> Building:
        if self._is_disposed:
            self._logger.error("База удалена - строительство здания запрещено")
            return None
        if len(self._buildings) >= self._max_buildings:
            self._logger.debug("База не построила здание (достигнуто максимальное количество)")
            return None
        pass

    def remove_unit(self, unit_id: int):
        unit = self._units.pop(unit_id, None)
        if unit is None:
            self._logger.debug("База не удалила юнита (id не найден)")
            return None
        self._count_units -= 1
        self._logger.debug("База удалила юнита (id: %d)", unit_id)
        return unit

    def level_up(self):
        self._def_lvl += 1

    def dispose(self):
        if self._is_disposed:
            return
        self._is_disposed = True
        self._units.clear()
        self._count_units = 0
        self._mediator.notify_base_destroyed()
        self._logger.debug("База удалена")

    def take_damage(self, raw_damage: int):
        actual = (1.0 - self._def_lvl * 0.1) * raw_damage
        self._health -= actual
        if self._health <= 0:
            self._health = 0
            self._logger.debug("База получила смертельный урон: %d", raw_damage)
            self.dispose()
        return actual

    def get_unit(self, unit_id: int) -> Unit:
        if unit_id not in self._units:
            self._logger.error("Юнит (id: %d) отсутсвует", unit_id)
            raise RuntimeError(f"id: {unit_id} юнита не существует")
        return self._units[unit_id]

    def get_building(self, building_id: int) -> Building:
        if building_id not in self._buildings:
            self._logger.error("Здание (id: %d) отсутсвует", building_id)
            raise RuntimeError(f"id: {building_id} здания не существует")
        return self._buildings[building_id]

    def add_resources(self, resource: Resources, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        self._resources[resource] += amount

    def symbol(self):
        return "∆"