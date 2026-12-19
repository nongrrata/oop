from dataclasses import dataclass
from base import Base
from building_factory import BuildingFactory
from buildings.building import Building, BuildingType
from game_mediator import GameMediator
from map.terrain_map import TerrainMap
from neutral_object import NeutralObject, TreasureChest, Trap, Altar, EnergySource
from persistence import (
    GameMemento, UnitData, BuildingData, BaseData, MapData, NeutralObjectData, GameProgressData,
)
from resources_types import Resources
from strategies import ResourceStrategy, DamageStrategy, HealthRestoreStrategy
from systems.building_manager import BuildingManager
from systems.resource_system import ResourceSystem
from systems.unit_manager import UnitManager
from terrains.terrain import Plains, Forest, Hill, Pathway
from terrains.terrain_proxy import TerrainProxy
from units.archer import MedicArcher
from units.unit import Unit
from units_factory import UnitFactory

# Код ландшафта в файле = индекс в этом кортеже. Порядок менять нельзя без смены версии формата.
TERRAIN_CLASSES = (Plains, Forest, Hill, Pathway)

NEUTRAL_NAMES = (
    (TreasureChest, "treasure_chest"),
    (Trap, "trap"),
    (Altar, "altar"),
    (EnergySource, "energy_source"),
)
NEUTRAL_FACTORIES = {
    "treasure_chest": lambda: TreasureChest(ResourceStrategy()),
    "trap": lambda: Trap(DamageStrategy()),
    "altar": lambda: Altar(),
    "energy_source": lambda: EnergySource(HealthRestoreStrategy()),
}

# В игре нет приказов, очков действий, зарядов и "использованных" объектов (использованный
# нейтральный объект исчезает с карты), поэтому эти поля сохраняются константами.
NO_ORDER = "none"
STATE_ACTIVE = "active"
STATE_DESTROYED = "destroyed"


@dataclass
class _RestoredState:
    terrain_map: TerrainMap
    base: Base
    unit_manager: UnitManager
    resource_system: ResourceSystem
    building_manager: BuildingManager
    max_units: int
    width: int
    height: int


class GameEngine(GameMediator):
    """Originator паттерна Memento: умеет делать снимок всего состояния и восстанавливаться из него."""

    def __init__(self, logger=None):
        super().__init__(logger)
        self._map_width = 0
        self._map_height = 0
        self._max_units = 0
        self._turn_number = 0
        self._current_research: str | None = None
        self._research_progress = 0.0
        self._production_queue: list[str] = []
        self._active_missions: list[str] = []

    @property
    def turn_number(self) -> int: return self._turn_number

    def setup_map(self, width: int, height: int, max_units: int):
        super().setup_map(width, height, max_units)
        self._map_width, self._map_height, self._max_units = width, height, max_units

    def update_buildings(self):
        super().update_buildings()
        self._turn_number += 1

    def create_memento(self) -> GameMemento:
        if self._map is None or self._base is None:
            raise RuntimeError("Нечего сохранять: карта или база ещё не созданы")
        units = sorted(self._unit_manager.units.values(), key=lambda unit: unit.id)
        buildings = sorted(self._building_manager.buildings.values(), key=lambda building: building.id)
        map_data, neutral_data = self._capture_map()
        return GameMemento.create(
            units_data=[self._capture_unit(unit) for unit in units],
            base_data=self._capture_base(units, buildings),
            map_data=map_data,
            neutral_objects_data=neutral_data,
            game_progress_data=GameProgressData(
                current_research=self._current_research,
                research_progress=self._research_progress,
                production_queue=tuple(self._production_queue),
                turn_number=self._turn_number,
                active_missions=tuple(self._active_missions),
                next_unit_id=Unit.peek_next_id(),
                next_building_id=Building.peek_next_id(),
            ),
        )

    def restore(self, memento: GameMemento) -> None:
        """Полностью заменяет состояние. Новое состояние сначала строится целиком и только
        после этого подставляется, поэтому при ошибке текущая игра остаётся нетронутой."""
        if not isinstance(memento, GameMemento):
            raise TypeError("restore() ожидает GameMemento")
        unit_counter, building_counter = Unit.peek_next_id(), Building.peek_next_id()
        try:
            state = self._build_state(memento)
        except Exception as error:
            Unit.set_next_id(unit_counter)
            Building.set_next_id(building_counter)
            if isinstance(error, ValueError):
                raise
            raise ValueError(f"Снимок нельзя восстановить: {error}") from error

        progress = memento.game_progress_data
        self._map = state.terrain_map
        self._base = state.base
        self._unit_manager = state.unit_manager
        self._resource_system = state.resource_system
        self._building_manager = state.building_manager
        self._map_width, self._map_height, self._max_units = state.width, state.height, state.max_units
        self._turn_number = progress.turn_number
        self._current_research = progress.current_research
        self._research_progress = progress.research_progress
        self._production_queue = list(progress.production_queue)
        self._active_missions = list(progress.active_missions)
        Unit.set_next_id(progress.next_unit_id)
        Building.set_next_id(progress.next_building_id)

    # ---------- снимок ----------

    @staticmethod
    def _capture_unit(unit: Unit) -> UnitData:
        return UnitData(
            unit_id=unit.id, type=unit.get_type(), health=unit.health, attack=unit.attack,
            armor=unit.armor, x=unit.position[0], y=unit.position[1],
            current_order=NO_ORDER, action_points=0,
            state=STATE_ACTIVE if unit.is_alive() else STATE_DESTROYED,
            can_heal=unit.heal_flag if isinstance(unit, MedicArcher) else None,
        )

    @staticmethod
    def _capture_building(building: Building) -> BuildingData:
        return BuildingData(
            building_id=building.id, type=building.building_type.value, health=building.health,
            x=building.position[0], y=building.position[1], level=1,
            build_progress=building._build_progress, resource=building.resource,
        )

    def _capture_base(self, units: list[Unit], buildings: list[Building]) -> BaseData:
        resources = self._base.resources
        stock = self._resource_system
        return BaseData(
            health=self._base.health, defense_level=self._base.def_lvl, max_units=self._max_units,
            current_units=sum(1 for unit in units if unit.is_alive()),
            wood=resources[Resources.WOOD.value], metal=resources[Resources.METAL.value],
            gold=resources[Resources.GOLD.value], energy=0,
            x=self._base.position[0], y=self._base.position[1], is_destroyed=self._base.is_disposed,
            stock_wood=stock.wood, stock_metal=stock.metal, stock_gold=stock.gold,
            buildings=tuple(self._capture_building(building) for building in buildings),
        )

    def _capture_map(self) -> tuple[MapData, list[NeutralObjectData]]:
        terrain_rows, amount_rows, neutrals = [], [], []
        # координаты клеток 1-based: 1 <= x <= width, 1 <= y <= height; в массивах файла индексы 0-based
        for y in range(1, self._map_height + 1):
            terrain_row, amount_row = [], []
            for x in range(1, self._map_width + 1):
                cell = self._map.get_cell((x, y))
                real = cell.terrain.real_terrain
                terrain_row.append(self._terrain_code(real))
                amount_row.append(real.resource_amount)
                if cell.neutral is not None:
                    neutrals.append(NeutralObjectData(self._neutral_name(cell.neutral), x, y, False, 1))
            terrain_rows.append(tuple(terrain_row))
            amount_rows.append(tuple(amount_row))
        map_data = MapData(self._map_width, self._map_height, self._max_units,
                           tuple(terrain_rows), tuple(amount_rows))
        return map_data, neutrals

    @staticmethod
    def _terrain_code(terrain) -> int:
        for code, terrain_class in enumerate(TERRAIN_CLASSES):
            if type(terrain) is terrain_class:
                return code
        raise ValueError(f"Неизвестный тип ландшафта {type(terrain).__name__}")

    @staticmethod
    def _neutral_name(obj: NeutralObject) -> str:
        for neutral_class, name in NEUTRAL_NAMES:
            if isinstance(obj, neutral_class):
                return name
        raise ValueError(f"Неизвестный нейтральный объект {type(obj).__name__}")

    # ---------- восстановление ----------

    def _build_state(self, memento: GameMemento) -> _RestoredState:
        map_data, base_data = memento.map_data, memento.base_data
        progress = memento.game_progress_data

        def check_bounds(x: int, y: int, what: str):
            if not (1 <= x <= map_data.width and 1 <= y <= map_data.height):
                raise ValueError(f"{what}: позиция ({x}, {y}) вне карты {map_data.width}x{map_data.height}")

        terrain_map = TerrainMap(map_data.width, map_data.height, map_data.max_units)
        for y in range(1, map_data.height + 1):
            for x in range(1, map_data.width + 1):
                code = map_data.terrain_types[y - 1][x - 1]
                if code >= len(TERRAIN_CLASSES):
                    raise ValueError(f"Неизвестный код ландшафта {code} в клетке ({x}, {y})")
                terrain = TERRAIN_CLASSES[code]()
                amount = map_data.resource_amounts[y - 1][x - 1]
                if terrain.resource is None and amount != 0:
                    raise ValueError(f"В клетке ({x}, {y}) нет ресурса, но остаток {amount}")
                terrain.restore_resource_amount(amount)
                cell = terrain_map.get_cell((x, y))
                cell.set_terrain(TerrainProxy(terrain))
                cell.take_neutral()

        for item in memento.neutral_objects_data:
            check_bounds(item.x, item.y, f"нейтральный объект {item.type}")
            if item.is_used or item.charges == 0:
                continue
            cell = terrain_map.get_cell((item.x, item.y))
            if cell.neutral is not None:
                raise ValueError(f"В клетке ({item.x}, {item.y}) два нейтральных объекта")
            cell.set_neutral(NEUTRAL_FACTORIES[item.type]())

        check_bounds(base_data.x, base_data.y, "база")
        base = Base(base_data.health, base_data.defense_level, (base_data.x, base_data.y), self._game_logger)
        base.restore_state(
            base_data.health, base_data.defense_level,
            {Resources.WOOD.value: base_data.wood, Resources.METAL.value: base_data.metal,
             Resources.GOLD.value: base_data.gold},
            base_data.is_destroyed,
        )
        terrain_map.get_cell(base.position).place_base(base)

        resource_system = ResourceSystem()
        resource_system.restore(base_data.stock_wood, base_data.stock_metal, base_data.stock_gold)

        unit_manager = UnitManager(self._game_logger)
        factory = UnitFactory()
        for item in memento.units_data:
            if item.unit_id in unit_manager.units:
                raise ValueError(f"Повторяющийся id юнита {item.unit_id}")
            unit = factory.create_unit(item.type, item.x, item.y)
            if item.health > unit.max_health:
                raise ValueError(f"Юнит {item.unit_id}: здоровье {item.health} больше максимума {unit.max_health}")
            if item.armor < unit.armor:
                raise ValueError(f"Юнит {item.unit_id}: броня {item.armor} меньше базовой {unit.armor}")
            if (item.state == STATE_ACTIVE) != (item.health > 0):
                raise ValueError(f"Юнит {item.unit_id}: состояние '{item.state}' не соответствует здоровью")
            unit.restore_state(item.unit_id, item.health, item.attack, item.armor, (item.x, item.y))
            if isinstance(unit, MedicArcher):
                if item.can_heal is None:
                    raise ValueError(f"Юнит {item.unit_id}: у medic_archer нужно поле can_heal")
                unit.restore_heal_flag(item.can_heal)
            unit_manager.add_unit(unit)
            if unit.is_alive():
                check_bounds(item.x, item.y, f"юнит {item.unit_id}")
                terrain_map.get_cell(unit.position).place_unit(unit)

        building_manager = BuildingManager()
        building_factory = BuildingFactory()
        for item in base_data.buildings:
            if item.building_id in building_manager.buildings:
                raise ValueError(f"Повторяющийся id здания {item.building_id}")
            check_bounds(item.x, item.y, f"здание {item.building_id}")
            building = building_factory.build(BuildingType(item.type), (item.x, item.y))
            building.restore_state(item.building_id, item.health, item.build_progress, item.resource)
            building_manager.buildings[building.id] = building
            terrain_map.get_cell(building.position).place_building(building)

        if unit_manager.units and progress.next_unit_id <= max(unit_manager.units):
            raise ValueError("next_unit_id не больше существующих id юнитов")
        if building_manager.buildings and progress.next_building_id <= max(building_manager.buildings):
            raise ValueError("next_building_id не больше существующих id зданий")

        terrain_map.set_logger(self._game_logger)
        return _RestoredState(terrain_map, base, unit_manager, resource_system, building_manager,
                              map_data.max_units, map_data.width, map_data.height)
from dataclasses import dataclass
from base import Base
from building_factory import BuildingFactory
from buildings.building import Building, BuildingType
from game_mediator import GameMediator
from map.terrain_map import TerrainMap
from neutral_object import NeutralObject, TreasureChest, Trap, Altar, EnergySource
from persistence import (
    GameMemento, UnitData, BuildingData, BaseData, MapData, NeutralObjectData, GameProgressData,
)
from resources_types import Resources
from strategies import ResourceStrategy, DamageStrategy, HealthRestoreStrategy
from systems.building_manager import BuildingManager
from systems.resource_system import ResourceSystem
from systems.unit_manager import UnitManager
from terrains.terrain import Plains, Forest, Hill, Pathway
from terrains.terrain_proxy import TerrainProxy
from units.archer import MedicArcher
from units.unit import Unit
from units_factory import UnitFactory

TERRAIN_CLASSES = (Plains, Forest, Hill, Pathway)

NEUTRAL_NAMES = (
    (TreasureChest, "treasure_chest"),
    (Trap, "trap"),
    (Altar, "altar"),
    (EnergySource, "energy_source"),
)
NEUTRAL_FACTORIES = {
    "treasure_chest": lambda: TreasureChest(ResourceStrategy()),
    "trap": lambda: Trap(DamageStrategy()),
    "altar": lambda: Altar(),
    "energy_source": lambda: EnergySource(HealthRestoreStrategy()),
}

NO_ORDER = "none"
STATE_ACTIVE = "active"
STATE_DESTROYED = "destroyed"


@dataclass
class _RestoredState:
    terrain_map: TerrainMap
    base: Base
    unit_manager: UnitManager
    resource_system: ResourceSystem
    building_manager: BuildingManager
    max_units: int
    width: int
    height: int


class GameEngine(GameMediator):
    def __init__(self, logger=None):
        super().__init__(logger)
        self._map_width = 0
        self._map_height = 0
        self._max_units = 0
        self._turn_number = 0
        self._current_research: str | None = None
        self._research_progress = 0.0
        self._production_queue: list[str] = []
        self._active_missions: list[str] = []

    @property
    def turn_number(self) -> int: return self._turn_number

    def setup_map(self, width: int, height: int, max_units: int):
        super().setup_map(width, height, max_units)
        self._map_width, self._map_height, self._max_units = width, height, max_units

    def update_buildings(self):
        super().update_buildings()
        self._turn_number += 1

    def create_memento(self) -> GameMemento:
        if self._map is None or self._base is None:
            raise RuntimeError("Нечего сохранять: карта или база ещё не созданы")
        units = sorted(self._unit_manager.units.values(), key=lambda unit: unit.id)
        buildings = sorted(self._building_manager.buildings.values(), key=lambda building: building.id)
        map_data, neutral_data = self._capture_map()
        return GameMemento.create(
            units_data=[self._capture_unit(unit) for unit in units],
            base_data=self._capture_base(units, buildings),
            map_data=map_data,
            neutral_objects_data=neutral_data,
            game_progress_data=GameProgressData(
                current_research=self._current_research,
                research_progress=self._research_progress,
                production_queue=tuple(self._production_queue),
                turn_number=self._turn_number,
                active_missions=tuple(self._active_missions),
                next_unit_id=Unit.peek_next_id(),
                next_building_id=Building.peek_next_id(),
            ),
        )

    def restore(self, memento: GameMemento) -> None:
        if not isinstance(memento, GameMemento):
            raise TypeError("restore() ожидает GameMemento")
        unit_counter, building_counter = Unit.peek_next_id(), Building.peek_next_id()
        try:
            state = self._build_state(memento)
        except Exception as error:
            Unit.set_next_id(unit_counter)
            Building.set_next_id(building_counter)
            if isinstance(error, ValueError):
                raise
            raise ValueError(f"Снимок нельзя восстановить: {error}") from error

        progress = memento.game_progress_data
        self._map = state.terrain_map
        self._base = state.base
        self._unit_manager = state.unit_manager
        self._resource_system = state.resource_system
        self._building_manager = state.building_manager
        self._map_width, self._map_height, self._max_units = state.width, state.height, state.max_units
        self._turn_number = progress.turn_number
        self._current_research = progress.current_research
        self._research_progress = progress.research_progress
        self._production_queue = list(progress.production_queue)
        self._active_missions = list(progress.active_missions)
        Unit.set_next_id(progress.next_unit_id)
        Building.set_next_id(progress.next_building_id)

    @staticmethod
    def _capture_unit(unit: Unit) -> UnitData:
        return UnitData(
            unit_id=unit.id, type=unit.get_type(), health=unit.health, attack=unit.attack,
            armor=unit.armor, x=unit.position[0], y=unit.position[1],
            current_order=NO_ORDER, action_points=0,
            state=STATE_ACTIVE if unit.is_alive() else STATE_DESTROYED,
            can_heal=unit.heal_flag if isinstance(unit, MedicArcher) else None,
        )

    @staticmethod
    def _capture_building(building: Building) -> BuildingData:
        return BuildingData(
            building_id=building.id, type=building.building_type.value, health=building.health,
            x=building.position[0], y=building.position[1], level=1,
            build_progress=building._build_progress, resource=building.resource,
        )

    def _capture_base(self, units: list[Unit], buildings: list[Building]) -> BaseData:
        resources = self._base.resources
        stock = self._resource_system
        return BaseData(
            health=self._base.health, defense_level=self._base.def_lvl, max_units=self._max_units,
            current_units=sum(1 for unit in units if unit.is_alive()),
            wood=resources[Resources.WOOD.value], metal=resources[Resources.METAL.value],
            gold=resources[Resources.GOLD.value], energy=0,
            x=self._base.position[0], y=self._base.position[1], is_destroyed=self._base.is_disposed,
            stock_wood=stock.wood, stock_metal=stock.metal, stock_gold=stock.gold,
            buildings=tuple(self._capture_building(building) for building in buildings),
        )

    def _capture_map(self) -> tuple[MapData, list[NeutralObjectData]]:
        terrain_rows, amount_rows, neutrals = [], [], []
        for y in range(self._map_height):
            terrain_row, amount_row = [], []
            for x in range(self._map_width):
                cell = self._map.get_cell((x, y))
                real = cell.terrain.real_terrain
                terrain_row.append(self._terrain_code(real))
                amount_row.append(real.resource_amount)
                if cell.neutral is not None:
                    neutrals.append(NeutralObjectData(self._neutral_name(cell.neutral), x, y, False, 1))
            terrain_rows.append(tuple(terrain_row))
            amount_rows.append(tuple(amount_row))
        map_data = MapData(self._map_width, self._map_height, self._max_units,
                           tuple(terrain_rows), tuple(amount_rows))
        return map_data, neutrals

    @staticmethod
    def _terrain_code(terrain) -> int:
        for code, terrain_class in enumerate(TERRAIN_CLASSES):
            if type(terrain) is terrain_class:
                return code
        raise ValueError(f"Неизвестный тип ландшафта {type(terrain).__name__}")

    @staticmethod
    def _neutral_name(obj: NeutralObject) -> str:
        for neutral_class, name in NEUTRAL_NAMES:
            if isinstance(obj, neutral_class):
                return name
        raise ValueError(f"Неизвестный нейтральный объект {type(obj).__name__}")

    def _build_state(self, memento: GameMemento) -> _RestoredState:
        map_data, base_data = memento.map_data, memento.base_data
        progress = memento.game_progress_data

        def check_bounds(x: int, y: int, what: str):
            if not (0 <= x < map_data.width and 0 <= y < map_data.height):
                raise ValueError(f"{what}: позиция ({x}, {y}) вне карты {map_data.width}x{map_data.height}")

        terrain_map = TerrainMap(map_data.width, map_data.height, map_data.max_units)
        for y in range(map_data.height):
            for x in range(map_data.width):
                code = map_data.terrain_types[y][x]
                if code >= len(TERRAIN_CLASSES):
                    raise ValueError(f"Неизвестный код ландшафта {code} в клетке ({x}, {y})")
                terrain = TERRAIN_CLASSES[code]()
                amount = map_data.resource_amounts[y][x]
                if terrain.resource is None and amount != 0:
                    raise ValueError(f"В клетке ({x}, {y}) нет ресурса, но остаток {amount}")
                terrain.restore_resource_amount(amount)
                cell = terrain_map.get_cell((x, y))
                cell.set_terrain(TerrainProxy(terrain))
                cell.take_neutral()

        for item in memento.neutral_objects_data:
            check_bounds(item.x, item.y, f"нейтральный объект {item.type}")
            if item.is_used or item.charges == 0:
                continue
            cell = terrain_map.get_cell((item.x, item.y))
            if cell.neutral is not None:
                raise ValueError(f"В клетке ({item.x}, {item.y}) два нейтральных объекта")
            cell.set_neutral(NEUTRAL_FACTORIES[item.type]())

        check_bounds(base_data.x, base_data.y, "база")
        base = Base(base_data.health, base_data.defense_level, (base_data.x, base_data.y), self._game_logger)
        base.restore_state(
            base_data.health, base_data.defense_level,
            {Resources.WOOD.value: base_data.wood, Resources.METAL.value: base_data.metal,
             Resources.GOLD.value: base_data.gold},
            base_data.is_destroyed,
        )
        terrain_map.get_cell(base.position).place_base(base)

        resource_system = ResourceSystem()
        resource_system.restore(base_data.stock_wood, base_data.stock_metal, base_data.stock_gold)

        unit_manager = UnitManager(self._game_logger)
        factory = UnitFactory()
        for item in memento.units_data:
            if item.unit_id in unit_manager.units:
                raise ValueError(f"Повторяющийся id юнита {item.unit_id}")
            unit = factory.create_unit(item.type, item.x, item.y)
            if item.health > unit.max_health:
                raise ValueError(f"Юнит {item.unit_id}: здоровье {item.health} больше максимума {unit.max_health}")
            if item.armor < unit.armor:
                raise ValueError(f"Юнит {item.unit_id}: броня {item.armor} меньше базовой {unit.armor}")
            if (item.state == STATE_ACTIVE) != (item.health > 0):
                raise ValueError(f"Юнит {item.unit_id}: состояние '{item.state}' не соответствует здоровью")
            unit.restore_state(item.unit_id, item.health, item.attack, item.armor, (item.x, item.y))
            if isinstance(unit, MedicArcher):
                if item.can_heal is None:
                    raise ValueError(f"Юнит {item.unit_id}: у medic_archer нужно поле can_heal")
                unit.restore_heal_flag(item.can_heal)
            unit_manager.add_unit(unit)
            if unit.is_alive():
                check_bounds(item.x, item.y, f"юнит {item.unit_id}")
                terrain_map.get_cell(unit.position).place_unit(unit)

        building_manager = BuildingManager()
        building_factory = BuildingFactory()
        for item in base_data.buildings:
            if item.building_id in building_manager.buildings:
                raise ValueError(f"Повторяющийся id здания {item.building_id}")
            check_bounds(item.x, item.y, f"здание {item.building_id}")
            building = building_factory.build(BuildingType(item.type), (item.x, item.y))
            building.restore_state(item.building_id, item.health, item.build_progress, item.resource)
            building_manager.buildings[building.id] = building
            terrain_map.get_cell(building.position).place_building(building)

        if unit_manager.units and progress.next_unit_id <= max(unit_manager.units):
            raise ValueError("next_unit_id не больше существующих id юнитов")
        if building_manager.buildings and progress.next_building_id <= max(building_manager.buildings):
            raise ValueError("next_building_id не больше существующих id зданий")

        terrain_map.set_logger(self._game_logger)
        return _RestoredState(terrain_map, base, unit_manager, resource_system, building_manager,
                              map_data.max_units, map_data.width, map_data.height)
