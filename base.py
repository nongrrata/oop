from resources_types import Resources
from game_logging import ILogger, NullLogger

class Base:
    def __init__(self, health: int, def_lvl: int, position: tuple[int, int], logger: ILogger | None = None):
        self._health = health
        self._def_lvl = def_lvl
        self._resources: dict[str, int] = {
            Resources.WOOD.value: 0,
            Resources.METAL.value: 0,
            Resources.GOLD.value: 0
        }
        self._position = position
        self._is_disposed = False
        self._game_logger: ILogger = logger if logger is not None else NullLogger()

    def __str__(self) -> str:
        return (f"Base(hp={self._health}, def_lvl={self._def_lvl}, pos={self._position}, "
                f"wood={self._resources[Resources.WOOD.value]}, metal={self._resources[Resources.METAL.value]}, "
                f"gold={self._resources[Resources.GOLD.value]})")

    @property
    def position(self) -> tuple[int, int]: return self._position

    @property
    def health(self) -> float: return self._health

    @property
    def def_lvl(self) -> int: return self._def_lvl

    @property
    def resources(self) -> dict[str, int]: return dict(self._resources)

    @property
    def is_disposed(self) -> bool: return self._is_disposed

    def restore_state(self, health: float, def_lvl: int, resources: dict[str, int], is_disposed: bool):
        self._health = health
        self._def_lvl = def_lvl
        self._resources = dict(resources)
        self._is_disposed = is_disposed

    def level_up(self):
        self._def_lvl += 1
        self._game_logger.info("BASE", f"Уровень защиты базы повышен до {self._def_lvl}")

    def dispose(self):
        if self._is_disposed:
            return
        self._is_disposed = True
        self._count_units = 0
        self._game_logger.info("BASE", "База удалена")

    def take_damage(self, raw_damage: int):
        actual = (1.0 - self._def_lvl * 0.1) * raw_damage
        self._health -= actual
        self._game_logger.info("BASE", f"База получила урон {actual}, hp {max(self._health, 0)}")
        if self._health <= 0:
            self._health = 0
            self._game_logger.alert("BASE", "База уничтожена")
            self.dispose()
        return actual

    def add_resources(self, resource: str, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        self._resources[resource] += amount
        self._game_logger.info("BASE", f"База получила {amount} {resource}")

    def symbol(self):
        return "∆"