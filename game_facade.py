from game_mediator import GameMediator
from game_logging import LoggingProxy

class GameFacade:
    def __init__(self, mediator: GameMediator, logger: LoggingProxy | None = None):
        self._mediator = mediator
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