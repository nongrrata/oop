from commands.command import Command

class ResearchCommand(Command):
    def __init__(self, facade):
        super().__init__(facade)

    def execute(self):
        self._facade.research()