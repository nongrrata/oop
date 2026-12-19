from persistence.file_validator import FileValidator
from persistence.memento import GameMemento


class GameLoader:
    def load(self, filename: str) -> GameMemento:
        """Валидирует файл (сигнатура, версия, CRC32) и строит снимок. Состояние игры не трогает."""
        body = FileValidator.read_body(filename)
        return GameMemento.from_body(body)
from persistence.file_validator import FileValidator
from persistence.memento import GameMemento

class GameLoader:
    def load(self, filename: str) -> GameMemento:
        body = FileValidator.read_body(filename)
        return GameMemento.from_body(body)
