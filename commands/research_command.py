from command import Command

class ResearchCommand(Command):
    def execute(self):
        self._mediator.start_research()