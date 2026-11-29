from abc import ABC, abstractmethod
from game_mediator import GameMediator

class Command(ABC):
    def __init__(self, mediator: GameMediator):
        self._mediator = mediator

    @abstractmethod
    def execute(self):
        pass