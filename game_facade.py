from game_mediator import GameMediator
from buildings.building import Building
import logging

class GameFacade:
    def __init__(self, mediator: GameMediator):
        self._mediator = mediator
        self._first_handler = None
        self._logger = logging.getLogger(__name__)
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
        self._logger.debug("Юнит %s создан", unit_type)
        self._mediator.update_buildings()

    def move_unit(self, unit_id: int, new_pos: tuple[int, int]):
        self._mediator.move_unit(unit_id, new_pos)
        self._logger.debug("Юнит перемещен")
        self._mediator.update_buildings()

    def attack(self, attacker_id: int, target_id: int):
        self._mediator.resolve_combat(attacker_id, target_id)
        self._logger.debug("Юнит %d нанес урон по юниту %d", attacker_id, target_id)
        self._mediator.update_buildings()

    def collect_resourse(self, unit_id: int, resource: str):
        self._mediator.collect_resource(unit_id, resource)
        self._logger.debug("Юнит %d собрал %s", unit_id, resource)
        self._mediator.update_buildings()

    def heal(self, healler_id: int | None, target_id: int):
        self._mediator.heal_unit(healler_id, target_id)
        self._logger.debug("Юнит %d вылечен", target_id)
        self._mediator.update_buildings()

    def build(self, building_type: str, pos: tuple[int, int]):
        self._mediator.build(building_type, pos)
        self._logger.debug("%s построен", building_type)
        self._mediator.update_buildings()

    def research(self):
        self._mediator.start_research()
        self._logger.debug("Иccледование завершено")
        self._mediator.update_buildings()

    def distribute_resourses(self, resource: str, amount: int, receiver: str):
        self._mediator.distribute_resource(resource, amount, receiver)
        self._logger.debug("%d %s отдано зданию", amount, resource)
        self._mediator.update_buildings()

    def produce_unit(self, unit_type: str):
        self._mediator.produce_unit(unit_type)
        self._logger.debug("Казарма создала %s", unit_type)
        self._mediator.update_buildings()

    def get_stats(self, scope: str) -> list[str]:
        self._last_stats = self._mediator.stats(scope)
        self._logger.debug("Запрошена статистика")
        self._mediator.update_buildings()
        return self._last_stats

    def process_input(self, input_string: str):
        return self._first_handler.handle(input_string)