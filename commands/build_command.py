from commands.command import Command

class BuildCommand(Command):
    def __init__(self, facade, building_type: str, pos: tuple[int, int]):
        super().__init__(facade)
        self._building_type = building_type
        self._pos = pos

    def execute(self):
        self._facade.build(self._building_type, self._pos)