from abc import ABC, abstractmethod
from units.unit_type_info import UnitTypeInfo
from copy import copy
from game_mediator import GameMediator
from systems.resource_system import Resources
import logging

class Unit(ABC):
    _next_id = 0

    @classmethod
    def next_id(cls) -> int:
        current_id = cls._next_id
        cls._next_id += 1
        return current_id

    def __init__(self, mediator: GameMediator, info: UnitTypeInfo, x: int, y: int):
        self._id = Unit.next_id()
        self._info = info
        self._current_health = info._max_health.value
        self._current_attack = info._base_attack.value
        self._current_armor_bonus = 0
        self._position = (x, y)
        self._current_order: str = ""
        self._mediator = mediator
        self._logger = logging.getLogger(__name__)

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
    def current_order(self): return self._current_order

    @property
    def id(self): return self._id

    @property
    def unit_type(self):
        for key, val in self._info._pool.items():
            if val == self._info:
                return key

    @abstractmethod
    def symbol(self) -> str: pass

    def set_order(self, order: str):
        self._current_order = order

    def clone(self) -> "Unit":
        new_unit = copy(self)
        new_unit._id = Unit.next_id()
        new_unit._position = (self._position[0], self._position[1])
        return new_unit

    @abstractmethod
    def get_type(self) -> str:
        pass

    def move(self, new_pos: tuple[int, int]):
        self._position = new_pos

    def take_damage(self, raw_damage: int):
        actual = max(0, raw_damage - self.armor)
        self._current_health -= actual
        if self._current_health < 0:
            self._current_health = 0
        return actual

    def is_alive(self) -> bool:
        return not self._current_health == 0

    def get_attack_boost(self, amount):
        self._current_attack += amount

    def heal(self):
        self._current_health = self._info._max_health.value

    def get_resourses(self, resource: Resources, amount: int):
        self._mediator.notify_resource_collected(resource, amount)