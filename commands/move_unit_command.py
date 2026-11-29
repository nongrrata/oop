from command import Command

class MoveUnitCommand(Command):
    def __init__(self, unit_id: int, new_pos: tuple[int, int]):
        self._unit_id = unit_id
        self._new_pos = new_pos

    def execute(self):
        self._mediator.move_unit(self._unit_id, self._new_pos)