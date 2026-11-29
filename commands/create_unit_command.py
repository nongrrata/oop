from command import Command

class CreateUnitCommand(Command):
    def __init__(self, type: str, pos: tuple[int, int]):
        self._type = type
        self._pos = pos

    def execute(self):
        self._mediator.create_unit(self._type, self._pos)