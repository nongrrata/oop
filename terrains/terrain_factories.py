from abc import ABC, abstractmethod
from terrains.terrain import Terrain, Plains, Pathway, Hill, Forest
from random import choices

class TerrainFactory(ABC):
    @abstractmethod
    def create(self) -> "Terrain":
        pass

class RandomTerrainFactory(TerrainFactory):
    def __init__(self):
        self._terrains = ["Plains", "Forest", "Hill", "Pathway"]
        self._weights = [0.5, 0.2, 0.2, 0.1]
    def create(self):
        choice = choices(self._terrains, weights=self._weights, k=1)[0]
        if choice == "Plains":
            return Plains()
        if choice == "Forest":
            return Forest()
        if choice == "Hill":
            return Hill()
        if choice == "Pathway":
            return Pathway()