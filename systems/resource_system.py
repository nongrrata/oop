from resources_types import Resources

class ResourceSystem:
    def __init__(self):
        self._resources: dict[str, int] = {
            Resources.WOOD.value: 50,
            Resources.METAL.value: 50,
            Resources.GOLD.value: 50
        }

    @property
    def wood(self) -> int: return self._resources[Resources.WOOD.value]

    @property
    def metal(self) -> int: return self._resources[Resources.METAL.value]

    @property
    def gold(self) -> int: return self._resources[Resources.GOLD.value]

    def restore(self, wood: int, metal: int, gold: int):
        self._resources = {
            Resources.WOOD.value: wood,
            Resources.METAL.value: metal,
            Resources.GOLD.value: gold
        }

    def get_resource(self, resource: str):
        return self._resources[resource]

    def add_resources(self, resource: str, amount: int):
        if amount <= 0:
            raise ValueError("Величина ресурсов должна быть положительной")
        self._resources[resource] += amount

    def spend_resources(self, resource: str, amount: int):
        if self._resources[resource] < amount:
            raise ValueError(f"Недостаточно {resource}")
        self._resources[resource] -= amount 