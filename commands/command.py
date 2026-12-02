from abc import ABC, abstractmethod
from game_facade import GameFacade

class Command(ABC):
    def __init__(self, facade: GameFacade):
        self._facade = facade

    @abstractmethod
    def execute(self):
        pass