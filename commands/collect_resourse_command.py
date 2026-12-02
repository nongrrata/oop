from commands.command import Command

class CollectResourseCommand(Command):
    def __init__(self, facade, unit_id: int, resource: str):
        super().__init__(facade)
        self._unit_id = unit_id
        self._resource = resource

    def execute(self):
        self._facade.collect_resourse(self._unit_id, self._resource)