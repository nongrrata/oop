from handlers.handler import Handler
from commands.research_command import ResearchCommand
import logging

class ResearchHandler(Handler):
    def __init__(self, facade):
        super().__init__(facade)
        self._logger = logging.getLogger(__name__)

    def handle(self, cmd: str) -> str:
        if cmd.startswith("research"):
            self._logger.debug("Введена команда research")
            return ResearchCommand(self._facade).execute()
        return super().handle(cmd)