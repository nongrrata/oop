from command import Command

class HealCommand(Command):
    def __init__(self, healler_id: int, target_id: int):
        self._healler_id = healler_id
        self._target_id = target_id

    def execute(self):
        self._mediator.heal_unit(self._healler_id | None, self._target_id)