from commands.command import Command

class AttackCommand(Command):
    def __init__(self, facade, attacker_id: int, target_id: int):
        super().__init__(facade)
        self._attacker_id = attacker_id
        self._target_id = target_id

    def execute(self):
        self._facade.attack(self._attacker_id, self._target_id)