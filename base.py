from resources_types import Resources
import logging

class Base:
    def __init__(self, health: int, max_units: int, max_buildings: int, def_lvl: int, position: tuple[int, int]):
        self._health = health
        self._def_lvl = def_lvl
        self._resources: dict[str, int] = {
            Resources.WOOD.value: 0,
            Resources.METAL.value: 0,
            Resources.GOLD.value: 0
        }
        self._position = position
        self._logger = logging.getLogger(__name__)
        self._is_disposed = False

    @property
    def position(self) -> tuple[int, int]: return self._position

    def level_up(self):
        self._def_lvl += 1

    def dispose(self):
        if self._is_disposed:
            return
        self._is_disposed = True
        self._count_units = 0
        self._logger.debug("База удалена")

    def take_damage(self, raw_damage: int):
        actual = (1.0 - self._def_lvl * 0.1) * raw_damage
        self._health -= actual
        if self._health <= 0:
            self._health = 0
            self._logger.debug("База получила смертельный урон: %d", raw_damage)
            self.dispose()
        return actual

    def add_resources(self, resource: str, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        self._resources[resource] += amount

    def symbol(self):
        return "∆"