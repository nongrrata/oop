from units.unit import Unit
from game_mediator import GameMediator

class CombatSystem:
    def __init__(self, mediator: GameMediator):
        self._mediator = mediator
        
    def calculate_damage(self, attacker: Unit, target: Unit):
        attacker_damage = attacker.attack
        target.take_damage(attacker_damage)
        self._mediator.notify_combat_resolved(attacker.id, target.id)