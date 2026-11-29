from command import Command
from enum import Enum

class StatsScopes(Enum):
    ALL = "all"
    UNITS = "units"
    BUILDINGS = "buildings"
    RESOURCES = "resources"

class StatsCommand(Command):
    def __init__(self, scope: StatsScopes):
        self._scope = scope

    def execute(self):
        self._mediator.stats(self._scope)