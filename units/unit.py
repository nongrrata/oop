from abc import ABC, abstractmethod
from units.unit_type_info import UnitTypeInfo
from copy import copy
from game_logging import ILogger, NullLogger

class Unit(ABC):
    _next_id = 0

    @classmethod
    def next_id(cls) -> int:
        current_id = cls._next_id
        cls._next_id += 1
        return current_id

    @classmethod
    def peek_next_id(cls) -> int:
        return Unit._next_id

    @classmethod
    def set_next_id(cls, value: int):
        Unit._next_id = value

    def __init__(self, info: UnitTypeInfo, x: int, y: int):
        self._id = Unit.next_id()
        self._info = info
        self._current_health = info._max_health.value
        self._current_attack = info._base_attack.value
        self._current_armor_bonus = 0
        self._position = (x, y)
        self._game_logger: ILogger = NullLogger()

    def set_logger(self, logger: ILogger):
        self._game_logger = logger

    def restore_state(self, unit_id: int, health: int, attack: int, armor: int, position: tuple[int, int]):
        self._id = unit_id
        self._current_health = health
        self._current_attack = attack
        self._current_armor_bonus = armor - self._info._base_armor.value
        self._position = position

    def __str__(self) -> str:
        return f"Unit(id={self._id}, type={self.get_type()}, hp={self._current_health}/{self.max_health}, pos={self._position})"

    @property
    def cost(self): return self._info._cost

    @property
    def max_health(self): return self._info._max_health.value

    @property
    def health(self): return self._current_health

    @property
    def armor(self): return self._info._base_armor.value + self._current_armor_bonus

    @property
    def attack(self): return self._current_attack

    @property
    def speed(self): return self._info._base_speed

    @property
    def position(self): return self._position

    @property
    def id(self): return self._id

    @property
    def unit_type(self):
        for key, val in self._info._pool.items():
            if val == self._info:
                return key

    @abstractmethod
    def symbol(self) -> str: pass

    def clone(self) -> "Unit":
        new_unit = copy(self)
        new_unit._id = Unit.next_id()
        new_unit._position = (self._position[0], self._position[1])
        return new_unit

    @abstractmethod
    def get_type(self) -> str:
        pass

    def move(self, new_pos: tuple[int, int]):
        old_pos = self._position
        self._position = new_pos
        self._game_logger.info(f"UNIT:{self._id}", f"{self.get_type()} переместился {old_pos} -> {new_pos}")

    def take_damage(self, raw_damage: int):
        actual = max(0, raw_damage - self.armor)
        self._current_health -= actual
        if self._current_health < 0:
            self._current_health = 0
        source = f"UNIT:{self._id}"
        self._game_logger.info(source, f"{self.get_type()} получил урон {actual}, hp {self._current_health}/{self.max_health}")
        if self._current_health == 0:
            self._game_logger.alert(source, f"{self.get_type()} уничтожен")
        return actual

    def is_alive(self) -> bool:
        return not self._current_health == 0

    def get_attack_boost(self, amount):
        self._current_attack += amount

    def heal(self):
        self._current_health = self._info._max_health.value

    def get_gold(self, amount: int) -> int:
        return amount