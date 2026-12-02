from commands.command import Command

class ProduceUnitCommand(Command):
    def __init__(self, facade, unit_type: str):
        super().__init__(facade)
        self._unit_type = unit_type

    def execute(self):
        self._facade.produce_unit(self._unit_type)