from commands.command import Command

class SetLoggerCommand(Command):
    def __init__(self, facade, kind: str, path: str | None):
        super().__init__(facade)
        self._kind = kind
        self._path = path

    def execute(self):
        return self._facade.set_logger(self._kind, self._path)
