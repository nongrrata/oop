from commands.command import Command

class HealCommand(Command):
    def __init__(self, facade, healler_id: int | None, target_id: int):
        super().__init__(facade)
        self._healler_id = healler_id
        self._target_id = target_id

    def execute(self):
        self._facade.heal(self._healler_id, self._target_id)