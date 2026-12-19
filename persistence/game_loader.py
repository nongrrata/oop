from persistence.file_validator import FileValidator
from persistence.memento import GameMemento

class GameLoader:
    def load(self, filename: str) -> GameMemento:
        body = FileValidator.read_body(filename)
        return GameMemento.from_body(body)
