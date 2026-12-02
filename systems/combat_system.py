from units.unit import Unit

class CombatSystem:        
    def calculate_damage(self, attacker: Unit, target: Unit):
        attacker_damage = attacker.attack
        target.take_damage(attacker_damage)