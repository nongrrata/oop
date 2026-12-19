import os
from persistence.memento import GameMemento
from persistence.save_format import encode_file


class GameSaver:
    def save(self, engine, filename: str) -> GameMemento:
        """Снимает состояние движка и атомарно записывает файл (через временный файл)."""
        memento: GameMemento = engine.create_memento()
        data = encode_file(memento.version, memento.to_body())
        tmp_name = f"{filename}.tmp"
        try:
            with open(tmp_name, "wb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            os.replace(tmp_name, filename)
        except BaseException:
            try:
                os.remove(tmp_name)
            except OSError:
                pass
            raise
        return memento
import os
from persistence.memento import GameMemento
from persistence.save_format import encode_file

class GameSaver:
    def save(self, engine, filename: str) -> GameMemento:
        memento: GameMemento = engine.create_memento()
        data = encode_file(memento.version, memento.to_body())
        tmp_name = f"{filename}.tmp"
        try:
            with open(tmp_name, "wb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            os.replace(tmp_name, filename)
        except BaseException:
            try:
                os.remove(tmp_name)
            except OSError:
                pass
            raise
        return memento
