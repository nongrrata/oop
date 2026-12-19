from game_mediator import GameMediator
from game_logging import LoggingProxy
from persistence import GameSaver, GameLoader

class GameFacade:
    def __init__(self, mediator: GameMediator, logger: LoggingProxy | None = None,
                 saver: GameSaver | None = None, loader: GameLoader | None = None):
        self._mediator = mediator
        self._saver = saver if saver is not None else GameSaver()
        self._loader = loader if loader is not None else GameLoader()
        self._game_logger: LoggingProxy = logger if logger is not None else LoggingProxy()
        self._first_handler = None
        self._last_stats: list[str] | None = None

    @property
    def terrain_map(self): return self._mediator.terrain_map

    @property
    def last_stats(self) -> list[str] | None:
        return self._last_stats

    def clear_last_stats(self):
        self._last_stats = None

    def set_first_handler(self, hanlder):
        self._first_handler = hanlder

    def create_unit(self, unit_type: str, pos: tuple[int, int]):
        self._mediator.create_unit(unit_type, pos)

    def move_unit(self, unit_id: int, new_pos: tuple[int, int]):
        self._mediator.move_unit(unit_id, new_pos)

    def attack(self, attacker_id: int, target_id: int):
        self._mediator.resolve_combat(attacker_id, target_id)

    def collect_resourse(self, unit_id: int, resource: str):
        self._mediator.collect_resource(unit_id, resource)

    def heal(self, healler_id: int | None, target_id: int):
        self._mediator.heal_unit(healler_id, target_id)

    def build(self, building_type: str, pos: tuple[int, int]):
        self._mediator.build(building_type, pos)

    def research(self):
        self._mediator.start_research()

    def distribute_resourses(self, resource: str, amount: int, receiver: str):
        self._mediator.distribute_resource(resource, amount, receiver)

    def produce_unit(self, unit_type: str):
        self._mediator.produce_unit(unit_type)

    def save_game(self, filename: str) -> str:
        try:
            memento = self._saver.save(self._mediator, filename)
        except Exception as error:
            self._game_logger.error("SAVE", f"не удалось сохранить '{filename}': {error}")
            raise
        message = f"Игра сохранена: {filename} (CRC32 {memento.checksum:08x})"
        self._game_logger.info("SAVE", message)
        self._last_stats = [message]
        return message

    def load_game(self, filename: str) -> str:
        try:
            memento = self._loader.load(filename)
            self._mediator.restore(memento)
        except Exception as error:
            self._game_logger.error("LOAD", f"не удалось загрузить '{filename}': {error}")
            raise
        message = f"Игра загружена: {filename}"
        self._game_logger.info("LOAD", f"{message}, юнитов: {len(memento.units_data)}, "
                                       f"зданий: {len(memento.base_data.buildings)}")
        self._last_stats = [message, f"units: {len(memento.units_data)}, "
                                     f"buildings: {len(memento.base_data.buildings)}, "
                                     f"turn: {memento.game_progress_data.turn_number}"]
        return message

    def get_stats(self, scope: str) -> list[str]:
        self._last_stats = self._mediator.stats(scope)
        return self._last_stats

    def set_logger(self, kind: str, path: str | None = None) -> str:
        return self._game_logger.set_logger_from_string(kind, path)

    def set_format(self, kind: str) -> str:
        return self._game_logger.set_formatter_from_string(kind)

    def close_logger(self):
        self._game_logger.close()

    def process_input(self, input_string: str):
        self._game_logger.info("USER", f"команда: {input_string}")
        try:
            return self._first_handler.handle(input_string)
        except Exception as error:
            self._game_logger.error("USER", f"'{input_string}' завершилась ошибкой: {error}")
            raise