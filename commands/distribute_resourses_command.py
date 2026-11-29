from command import Command
from systems.resource_system import Resources
from buildings.building import Building

class DistributeResoursesCommand(Command):
    def __init__(self, resource: Resources, amount: int, receiver: Building):
        self._resource = resource
        self._amount = amount
        self._receiver = receiver

    def execute(self):
        self._mediator.distribute_resource(self._resource, self._amount, self._receiver)