from commands.command import Command

class SetFormatCommand(Command):
    def __init__(self, facade, kind: str):
        super().__init__(facade)
        self._kind = kind

    def execute(self):
        return self._facade.set_format(self._kind)
