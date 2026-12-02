from commands.command import Command

class MoveUnitCommand(Command):
    def __init__(self, facade, unit_id: int, new_pos: tuple[int, int]):
        super().__init__(facade)
        self._unit_id = unit_id
        self._new_pos = new_pos

    def execute(self):
        self._facade.move_unit(self._unit_id, self._new_pos)