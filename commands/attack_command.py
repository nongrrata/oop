from command import Command

class AttackCommand(Command):
    def __init__(self, attacker_id: int, target_id: int):
        self._attacker_id = attacker_id
        self._target_id = target_id

    def execute(self):
        self._mediator.resolve_combat(self._attacker_id, self._target_id)