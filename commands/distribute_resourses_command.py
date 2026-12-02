from commands.command import Command

class DistributeResoursesCommand(Command):
    def __init__(self, facade, resource: str, amount: int, receiver_id: int):
        super().__init__(facade)
        self._resource = resource
        self._amount = amount
        self._receiver_id = receiver_id

    def execute(self):
        self._facade.distribute_resourses(self._resource, self._amount, self._receiver_id)