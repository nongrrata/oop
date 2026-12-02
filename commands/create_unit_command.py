from commands.command import Command

class CreateUnitCommand(Command):
    def __init__(self, facade, type: str, pos: tuple[int, int]):
        super().__init__(facade)
        self._type = type
        self._pos = pos

    def execute(self):
        self._facade.create_unit(self._type, self._pos)