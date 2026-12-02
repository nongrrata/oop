from commands.command import Command
from enum import Enum

class StatsCommand(Command):
    def __init__(self, facade, scope: str):
        super().__init__(facade)
        self._scope = scope

    def execute(self):
        stats = self._facade.get_stats(self._scope)
        if not stats:
            return f"Статистика '{self._scope}': пусто"
        return f"Статистика '{self._scope}': {len(stats)} строк(и)"