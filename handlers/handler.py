from abc import ABC
from game_facade import GameFacade

class Handler(ABC):
    def __init__(self, facade: GameFacade):
        self._next: "Handler" | None = None
        self._facade = facade

    def set_next(self, nxt: "Handler") -> "Handler":
        self._next = nxt
        return nxt 

    def handle(self, cmd: str) -> str:
        if self._next is not None:
            return self._next.handle(cmd)
        return "Неизвестная команда"