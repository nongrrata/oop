from enum import Enum
from game_mediator import GameMediator

class Resources(Enum):
    WOOD = "wood"
    METAL = "metal"
    GOLD = "gold"

class ResourceSystem:
    def __init__(self, mediator: GameMediator, wood: int, metal: int, gold: int):
        self._resources: dict[Resources, int] = {
            Resources.WOOD: wood,
            Resources.METAL: metal,
            Resources.GOLD: gold
        }
        self._mediator = mediator

    @property
    def wood(self) -> int: return self._resources[Resources.WOOD]

    @property
    def metal(self) -> int: return self._resources[Resources.METAL]

    @property
    def gold(self) -> int: return self._resources[Resources.GOLD]

    def get_resource(self, resource: Resources):
        return self._resources[resource]

    def add_resources(self, resource: Resources, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        self._resources[resource] += amount

    def spend_resources(self, resource: Resources, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        if resource == Resources.WOOD:
            if self._resources[Resources.WOOD] < amount:
                raise ValueError("Недостаточно дерева")
            self._resources[Resources.WOOD] -= amount
        elif resource == Resources.METAL:
            if self._resources[Resources.METAL] < amount:
                raise ValueError("Недостаточно металла")
            self._resources[Resources.METAL] -= amount
        elif resource == Resources.GOLD:
            if self._resources[Resources.GOLD] < amount:
                raise ValueError("Недостаточно золота")
            self._resources[Resources.GOLD] -= amount     