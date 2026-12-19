from commands.command import Command

class SaveCommand(Command):
    def __init__(self, facade, filename: str):
        super().__init__(facade)
        self._filename = filename

    def execute(self):
        return self._facade.save_game(self._filename)
