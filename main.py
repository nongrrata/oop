from units.unit_type_info import UnitTypeInfo, UnitType
from attributes.health import Health
from attributes.attack import Attack
from attributes.armor import Armor
import logging
import logging.handlers
from game_facade import GameFacade
from game_mediator import GameMediator
from handlers.create_handler import CreateHandler
from handlers.attack_handler import AttackHandler
from handlers.build_handler import BuildHandler
from handlers.collect_handler import CollectHandler
from handlers.heal_handler import HealHandler
from handlers.move_handler import MoveHandler
from handlers.produce_handler import ProduceHandler
from handlers.research_handler import ResearchHandler
from handlers.stats_handler import StatsHandler
from handlers.distribute_res_handler import DistributeHandler
from game_loop import GameLoop

def set_units_info():
    UnitTypeInfo._pool[UnitType.INFANTRY] = UnitTypeInfo(Health(100), Armor(10), Attack(20), 13.0, 15, UnitType.INFANTRY)
    UnitTypeInfo._pool[UnitType.ARCHER] = UnitTypeInfo(Health(75), Armor(10), Attack(25), 12.0, 10, UnitType.ARCHER)
    UnitTypeInfo._pool[UnitType.CAVALRY] = UnitTypeInfo(Health(125), Armor(5), Attack(15), 15.0, 35, UnitType.CAVALRY)

def setup_logging():
    root = logging.getLogger()

    if root.handlers:
        return

    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )

    file = logging.handlers.RotatingFileHandler(
        "game.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file.setFormatter(formatter)
    file.setLevel(logging.DEBUG)

    root.setLevel(logging.DEBUG)
    root.addHandler(file)

def build_chain(facade: GameFacade):
    create = CreateHandler(facade)
    attack = AttackHandler(facade)
    build = BuildHandler(facade)
    collect = CollectHandler(facade)
    heal = HealHandler(facade)
    move = MoveHandler(facade)
    produce = ProduceHandler(facade)
    research = ResearchHandler(facade)
    stats = StatsHandler(facade)
    distribute = DistributeHandler(facade)

    create.set_next(attack).set_next(build).set_next(collect).set_next(heal).set_next(move) \
    .set_next(produce).set_next(research).set_next(stats).set_next(distribute)

    return create

def build_game() -> GameFacade:
    mediator = GameMediator()
    mediator.setup_map(12, 17, 35)
    mediator.setup_base(200, 20, 1, (1, 1))
    facade = GameFacade(mediator)
    first_handler = build_chain(facade)
    facade.set_first_handler(first_handler)
    return facade

if __name__ == "__main__":
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.debug("Запуск...")

    set_units_info()
    facade = build_game()
    loop = GameLoop(facade, facade.terrain_map)
    loop.run()