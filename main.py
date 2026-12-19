from units.unit_type_info import UnitTypeInfo, UnitType
from attributes.health import Health
from attributes.attack import Attack
from attributes.armor import Armor
from game_facade import GameFacade
from game_engine import GameEngine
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
from handlers.set_logger_handler import SetLoggerHandler
from handlers.set_format_handler import SetFormatHandler
from handlers.save_handler import SaveHandler
from handlers.load_handler import LoadHandler
from game_logging import LoggingProxy, NullLogger, TextFormatter
from game_loop import GameLoop

def set_units_info():
    UnitTypeInfo._pool[UnitType.INFANTRY] = UnitTypeInfo(Health(100), Armor(10), Attack(20), 13.0, 15, UnitType.INFANTRY)
    UnitTypeInfo._pool[UnitType.ARCHER] = UnitTypeInfo(Health(75), Armor(10), Attack(25), 12.0, 10, UnitType.ARCHER)
    UnitTypeInfo._pool[UnitType.CAVALRY] = UnitTypeInfo(Health(125), Armor(5), Attack(15), 15.0, 35, UnitType.CAVALRY)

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
    set_logger = SetLoggerHandler(facade)
    set_format = SetFormatHandler(facade)
    save = SaveHandler(facade)
    load = LoadHandler(facade)

    create.set_next(attack).set_next(build).set_next(collect).set_next(heal).set_next(move) \
    .set_next(produce).set_next(research).set_next(stats).set_next(distribute).set_next(set_logger).set_next(set_format) \
    .set_next(save).set_next(load)

    return create

def build_game() -> GameFacade:
    logger = LoggingProxy(NullLogger(), TextFormatter())
    mediator = GameEngine(logger)
    mediator.setup_map(12, 17, 35)
    mediator.setup_base(200, 1, (1, 1))
    facade = GameFacade(mediator, logger)
    first_handler = build_chain(facade)
    facade.set_first_handler(first_handler)
    return facade

def main():
    set_units_info()
    facade = build_game()
    loop = GameLoop(facade, facade.terrain_map)
    try:
        loop.run()
    finally:
        facade.close_logger()

if __name__ == "__main__":
    main()