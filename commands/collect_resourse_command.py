from command import Command
from systems.resource_system import Resources

class CollectResourseCommand(Command):
    def __init__(self, unit_id: int, resource: Resources):
        self._unit_id = unit_id
        self._resource = resource

    def execute(self):
        self._mediator.collect_resource(self._unit_id, self._resource)