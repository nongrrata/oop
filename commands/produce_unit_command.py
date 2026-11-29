from command import Command

class ProduceUnitCommand(Command):
    def __init__(self, unit_type: str):
        self._unit_type = unit_type

    def execute(self):
        self._mediator.produce_unit(self._unit_type)