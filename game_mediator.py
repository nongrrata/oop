from base import Base
from map.terrain_map import TerrainMap
from systems.unit_manager import UnitManager
from systems.resource_system import ResourceSystem, Resources
from systems.combat_system import CombatSystem
from systems.building_manager import BuildingManager
from math import dist
from units.archer import MedicArcher
from buildings.building import BuildingType
from neutral_object import TreasureChest
from stats_scopes import StatsScopes
import logging

class GameMediator:
    def __init__(self):
        self._base: Base = None
        self._map: TerrainMap = None
        self._unit_manager: UnitManager = UnitManager()
        self._resource_system: ResourceSystem = ResourceSystem()
        self._combat_system: CombatSystem = CombatSystem()
        self._building_manager: BuildingManager = BuildingManager()
        self._logger = logging.getLogger(__name__)

    @property
    def terrain_map(self) -> TerrainMap: return self._map

    def setup_map(self, width: int, height: int, max_units: int):
        self._map = TerrainMap(width, height, max_units)
        self._logger.debug("Карта инициализирована")

    def setup_base(self, health: int, max_units: int, def_lvl: int, pos: tuple[int, int]):
        self._base = Base(health, max_units, def_lvl, 0, pos)
        if self._map is None:
            raise RuntimeError("Попытка создать базу раньше карты")
        self._map.get_cell(pos).place_base(self._base)
        self._logger.debug("База на клетке (%d, %d) создана", pos[0], pos[1])

    def interact(self, unit_id: int):
        unit = self._unit_manager.get_unit_by_id(unit_id)
        obj = self._map.get_cell(unit.position).take_neutral()
        if obj is not None:
            obj.interact(unit)
            if obj is TreasureChest:
                self.notify_resource_collected(Resources("gold"), 50)
            self._logger.debug("Юнит (id: %d) использовал %s", unit_id, obj.symbol())

    def notify_resource_collected(self, resource: str, amount: int):
        self._resource_system.add_resources(resource, amount)
        self._base.add_resources(resource, self._resource_system.get_resource(resource))

    def notify_unit_destroyed(self, unit_id: int):
        unit = self._unit_manager.get_unit_by_id(unit_id)
        self._map.get_cell(unit.position).remove_unit()

    def notify_base_destroyed(self):
        self._map.get_cell(self._base.position).remove_base()

    def notify_combat_resolved(self, target_id: int):
        if self._unit_manager.get_unit_by_id(target_id).health == 0:
            self.notify_unit_destroyed(target_id)

    def notify_building_completed(self, building_id: int):
        building = self._building_manager.get_building_by_id(building_id)
        self._map.get_cell(building.position).place_building(building)

    def notify_research_completed(self):
        self._base.level_up()

    def create_unit(self, type: str, pos: tuple[int, int]):
        unit = self._unit_manager.create_unit(type, pos)
        cell = self._map.get_cell(unit.position)
        if not cell.is_unit_free():
            self._logger.error("Ошибка при спавне. Клетка (%d, %d) занята", pos[0], pos[1])
            self._unit_manager.remove_unit(unit.id)
            raise RuntimeError("Клетка занята")
        if not cell.terrain.is_passable(unit.get_type()):
            self._logger.error("Ошибка при спавне. %s не может пройти через ландшафт", type)
            self._unit_manager.remove_unit(unit.id)
            raise RuntimeError(f"{unit.get_type()} не может пройти через {cell.terrain.symbol}")
        self._map.place_unit_at(unit, unit.position)
        self.interact(unit.id)
        self.update_buildings()

    def move_unit(self, unit_id: int, new_pos: tuple[int, int]):
        unit = self._unit_manager.get_unit_by_id(unit_id)
        unit_cell = self._map.get_cell(unit.position)
        target_cell = self._map.get_cell(new_pos)
        if not target_cell.is_unit_free():
            self._logger.error("Ошибка при движении. Клетка (%d, %d) занята", new_pos[0], new_pos[1])
            raise RuntimeError("Клетка занята")
        if not target_cell.terrain.is_passable(unit.get_type()):
            self._logger.error("Ошибка при движении. Юнит (id: %d) не может пройти через ландшафт", unit_id)
            raise RuntimeError(f"{unit} не может пройти через {target_cell.terrain}")

        speed_modifier = unit_cell.terrain.get_speed_modifier(unit.unit_type)
        steps = unit.speed * speed_modifier
        if dist(unit.position, new_pos) > steps:
            self._logger.error("Ошибка при движении. Клетка (%d, %d) недоступна", new_pos[0], new_pos[1])
            raise RuntimeError(f"Не хватает скорости для передвижения на клетку {new_pos}")
        unit_cell.remove_unit()
        unit.move(new_pos)
        target_cell.place_unit(unit)
        self.interact(unit_id)
        self._logger.debug("Юнит (id: %d) переместился с (%d, %d) на (%d, %d)", unit_id, unit_cell.position[0], unit_cell.position[1], new_pos[0], new_pos[1])
        self.update_buildings()

    def resolve_combat(self, attacker_id: int, target_id: int):
        attacker = self._unit_manager.get_unit_by_id(attacker_id)
        target = self._unit_manager.get_unit_by_id(target_id)
        self._combat_system.calculate_damage(attacker, target)
        self.notify_combat_resolved(target_id)
        self.update_buildings()

    def collect_resource(self, unit_id: int, resource: str):
        unit = self._unit_manager.get_unit_by_id(unit_id)
        resource_pos = self._map.find_resource(unit.position, resource)
        self.move_unit(unit_id, resource_pos)
        self.notify_resource_collected(resource, self._map.get_cell(resource_pos).terrain.spend_resource())
        self.update_buildings()

    def heal_unit(self, healler_id: int | None, target_id: int):
        target = self._unit_manager.get_unit_by_id(target_id)
        if healler_id is None:
            if self._map.get_cell(target.position).building.building_type is BuildingType.HOSPITAL:
                self._map.get_cell(target.position).building.produce(target)
                return
            else:
                raise RuntimeError("Юнит не в госпитале")
        healler = self._unit_manager.get_unit_by_id(healler_id)
        if healler.get_type() != "medic_archer":
            raise RuntimeError("Лечить может только medic_archer или госпиталь")
        healler: MedicArcher
        if healler.can_heal():
            target.heal()
        else:
            raise RuntimeError("MedicArcher может лечить только 1 раз")
        self.update_buildings()

    def build(self, building_type: str, pos: tuple[int, int]):
        building = self._building_manager.build_building(BuildingType(building_type), pos)
        cell = self._map.get_cell(building.position)
        if not cell.is_building_free():
            self._logger.error("Ошибка при спавне. Клетка (%d, %d) занята", pos[0], pos[1])
            self._building_manager.remove_building(building.id)
            raise RuntimeError("Клетка занята")
        self._map.get_cell(building.position).place_building(building)
        self.update_buildings()

    def start_research(self):
        laboratory = self._building_manager.start_research()
        laboratory.spend_resource(50)
        self.notify_research_completed()
        self.update_buildings()

    def distribute_resource(self, resource: str, amount: int, receiver_id: int):
        self._resource_system.spend_resources(resource, amount)
        receiver = self._building_manager.get_building_by_id(receiver_id)
        receiver.get_resource(amount)
        self.update_buildings()

    def produce_unit(self, unit_type: str):
        barracks = self._building_manager.get_barracks()
        free_pos = self._map.find_free_cell(barracks.position)
        if free_pos is not None:
            unit = self._building_manager.produce_unit(unit_type)
            if barracks.resource >= unit.cost:
                barracks.spend_resource(unit.cost)
            else:
                raise RuntimeError("Не хватает ресурсов для создания юнита")
            self._unit_manager.add_unit(unit)
            cell = self._map.get_cell(free_pos)
            if not cell.is_unit_free():
                self._logger.error("Ошибка при спавне. Клетка (%d, %d) занята", free_pos[0], free_pos[1])
                self._unit_manager.remove_unit(unit.id)
                raise RuntimeError("Клетка занята")
            if not cell.terrain.is_passable(unit.get_type()):
                self._logger.error("Ошибка при спавне. %s не может пройти через ландшафт", unit_type)
                self._unit_manager.remove_unit(unit.id)
                raise RuntimeError(f"{unit.get_type()} не может пройти через {cell.terrain}")
            unit.move(free_pos)
            self._map.place_unit_at(unit, free_pos)
            self.interact(unit.id)
        else:
            raise RuntimeError("Невозможно создать юнита (нет места)")
        self.update_buildings()

    def stats(self, scope: str):
        res = []
        self.update_buildings()
        if StatsScopes(scope) is StatsScopes.UNITS:
            for unit in self._unit_manager.units.values():
                res.append(f"id: {unit.id}, type: {unit.get_type()}, health: {unit.health}/{unit.max_health}, armor: {unit.armor}, \
attack: {unit.attack}, position: {unit.position}")
            return res
        elif StatsScopes(scope) is StatsScopes.BUILDINGS:
            for building in self._building_manager.buildings.values():
                state = "done" if building.symbol() != "%" else "is building"
                res.append(f"id: {building.id}, type: {building.building_type}, health: {building.health}, state: {state}")
            return res
        elif StatsScopes(scope) is StatsScopes.RESOURCES:
            res.append(f"wood: {self._resource_system.wood}, metal: {self._resource_system.metal}, gold: {self._resource_system.gold}")
            return res
        elif StatsScopes(scope) is StatsScopes.ALL:
            res.append(f"units: {len(self._unit_manager.units)}, buildings: {len(self._building_manager.buildings)}, \
wood: {self._resource_system.wood}, metal: {self._resource_system.metal}, gold: {self._resource_system.gold}")
            return res
        else:
            raise RuntimeError("Неизвестный аргумент для статистики")

    def update_buildings(self):
        for building in self._building_manager.buildings.values():
            building.process()