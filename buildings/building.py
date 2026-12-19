from abc import ABC, abstractmethod
from enum import Enum
from copy import copy

class BuildingType(Enum):
    BARRACKS = "barracks"
    LABORATORY = "laboratory"
    HOSPITAL = "hospital"

class Building(ABC):
    _next_id = 0
    
    @classmethod
    def next_id(cls) -> int:
        current_id = cls._next_id
        cls._next_id += 1
        return current_id

    @classmethod
    def peek_next_id(cls) -> int:
        return Building._next_id

    @classmethod
    def set_next_id(cls, value: int):
        Building._next_id = value

    def __init__(self, type: BuildingType, health: int, position: tuple[int, int]):
        self._id = Building.next_id()
        self._type = type
        self._current_health = health
        self._position = position
        self._build_progress: float = 0.0
        self._resource: int = 0

    @property
    def health(self) -> int: return self._current_health

    @property
    def resource(self) -> int: return self._resource

    @property
    def id(self) -> int: return self._id

    @property
    def building_type(self) -> BuildingType: return self._type

    @property
    def position(self) -> tuple[int, int]: return self._position

    def restore_state(self, building_id: int, health: int, build_progress: float, resource: int):
        self._id = building_id
        self._current_health = health
        self._build_progress = build_progress
        self._resource = resource

    def get_resource(self, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурса должна быть положительной")
        self._resource += amount

    def spend_resource(self, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурса должна быть положительной")
        self._resource -= amount

    def is_completed(self) -> bool:
        return self._build_progress >= 1.0

    def take_damage(self, damage: int) -> int:
        if damage <= 0:
            raise ValueError("Величина урона должна быть положительной")
        self._current_health -= damage
        if self._current_health < 0:
            self._current_health = 0

    def clone(self):
        new_building = copy(self)
        new_building._id = Building.next_id()
        new_building._position = (self.position[0], self.position[1])
        return new_building

    @abstractmethod
    def update(self):
        pass

    def process(self):
        self.update()

    @abstractmethod
    def produce(self):
        pass

    @abstractmethod
    def symbol(self):
        pass