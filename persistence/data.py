"""DTO категорий состояния игры и их явная (де)сериализация.

Все DTO - frozen dataclass с tuple вместо list, поэтому снимок неизменяем и не
содержит ссылок на живые объекты. from_dict проверяет типы и диапазоны и при
любой ошибке выбрасывает ValueError.
"""
import math
from dataclasses import dataclass
from typing import Any

UNIT_STATES = ("active", "destroyed")
NEUTRAL_TYPES = ("treasure_chest", "trap", "altar", "energy_source")
MAX_MAP_SIDE = 200


def _obj(value: Any, what: str, keys: tuple[str, ...]) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{what}: ожидался объект")
    missing = [key for key in keys if key not in value]
    if missing:
        raise ValueError(f"{what}: нет полей {missing}")
    extra = [key for key in value if key not in keys]
    if extra:
        raise ValueError(f"{what}: неизвестные поля {extra}")
    return value


def _int(d: dict, key: str, what: str, minimum: int | None = None, maximum: int | None = None) -> int:
    value = d[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{what}.{key}: ожидалось целое число")
    if minimum is not None and value < minimum:
        raise ValueError(f"{what}.{key}: значение {value} меньше {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{what}.{key}: значение {value} больше {maximum}")
    return value


def _number(d: dict, key: str, what: str, minimum: float | None = None) -> int | float:
    value = d[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{what}.{key}: ожидалось конечное число")
    if minimum is not None and value < minimum:
        raise ValueError(f"{what}.{key}: значение {value} меньше {minimum}")
    return value


def _str(d: dict, key: str, what: str, allowed: tuple[str, ...] | None = None) -> str:
    value = d[key]
    if not isinstance(value, str):
        raise ValueError(f"{what}.{key}: ожидалась строка")
    if allowed is not None and value not in allowed:
        raise ValueError(f"{what}.{key}: недопустимое значение {value!r}")
    return value


def _opt_str(d: dict, key: str, what: str) -> str | None:
    if d[key] is None:
        return None
    return _str(d, key, what)


def _bool(d: dict, key: str, what: str) -> bool:
    if not isinstance(d[key], bool):
        raise ValueError(f"{what}.{key}: ожидалось true/false")
    return d[key]


def _list(d: dict, key: str, what: str) -> list:
    if not isinstance(d[key], list):
        raise ValueError(f"{what}.{key}: ожидался список")
    return d[key]


def _str_tuple(d: dict, key: str, what: str) -> tuple[str, ...]:
    items = _list(d, key, what)
    if not all(isinstance(item, str) for item in items):
        raise ValueError(f"{what}.{key}: ожидался список строк")
    return tuple(items)


def _grid(d: dict, key: str, what: str, width: int, height: int) -> tuple[tuple[int, ...], ...]:
    rows = _list(d, key, what)
    if len(rows) != height:
        raise ValueError(f"{what}.{key}: ожидалось {height} строк, получено {len(rows)}")
    result = []
    for row in rows:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError(f"{what}.{key}: каждая строка должна содержать {width} значений")
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in row):
            raise ValueError(f"{what}.{key}: ожидались неотрицательные целые числа")
        result.append(tuple(row))
    return tuple(result)


@dataclass(frozen=True)
class UnitData:
    unit_id: int
    type: str
    health: int
    attack: int
    armor: int
    x: int
    y: int
    current_order: str
    action_points: int
    state: str
    can_heal: bool | None  # только у medic_archer

    _KEYS = ("unit_id", "type", "health", "attack", "armor", "x", "y",
             "current_order", "action_points", "state", "can_heal")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "UnitData":
        what = "unit"
        d = _obj(raw, what, cls._KEYS)
        can_heal = d["can_heal"]
        if can_heal is not None and not isinstance(can_heal, bool):
            raise ValueError(f"{what}.can_heal: ожидалось true/false/null")
        return cls(
            unit_id=_int(d, "unit_id", what, 0), type=_str(d, "type", what),
            health=_int(d, "health", what, 0), attack=_int(d, "attack", what, 0),
            armor=_int(d, "armor", what, 0), x=_int(d, "x", what), y=_int(d, "y", what),
            current_order=_str(d, "current_order", what),
            action_points=_int(d, "action_points", what, 0),
            state=_str(d, "state", what, UNIT_STATES), can_heal=can_heal,
        )


@dataclass(frozen=True)
class BuildingData:
    building_id: int
    type: str
    health: int
    x: int
    y: int
    level: int
    build_progress: float
    resource: int

    _KEYS = ("building_id", "type", "health", "x", "y", "level", "build_progress", "resource")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "BuildingData":
        what = "building"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            building_id=_int(d, "building_id", what, 0), type=_str(d, "type", what),
            health=_int(d, "health", what, 0), x=_int(d, "x", what), y=_int(d, "y", what),
            level=_int(d, "level", what, 1),
            build_progress=_number(d, "build_progress", what, 0),
            resource=_int(d, "resource", what),  # у здания может быть отрицательным
        )


@dataclass(frozen=True)
class BaseData:
    health: float
    defense_level: int
    max_units: int
    current_units: int
    wood: int
    metal: int
    gold: int
    energy: int
    x: int
    y: int
    is_destroyed: bool
    stock_wood: int    # общий склад (ResourceSystem), отдельный от ресурсов самой базы
    stock_metal: int
    stock_gold: int
    buildings: tuple[BuildingData, ...]

    _KEYS = ("health", "defense_level", "max_units", "current_units", "wood", "metal", "gold",
             "energy", "x", "y", "is_destroyed", "stock_wood", "stock_metal", "stock_gold", "buildings")

    def to_dict(self) -> dict:
        result = {key: getattr(self, key) for key in self._KEYS if key != "buildings"}
        result["buildings"] = [building.to_dict() for building in self.buildings]
        return result

    @classmethod
    def from_dict(cls, raw: Any) -> "BaseData":
        what = "base"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            health=_number(d, "health", what, 0), defense_level=_int(d, "defense_level", what, 0),
            max_units=_int(d, "max_units", what, 0), current_units=_int(d, "current_units", what, 0),
            wood=_int(d, "wood", what, 0), metal=_int(d, "metal", what, 0),
            gold=_int(d, "gold", what, 0), energy=_int(d, "energy", what, 0),
            x=_int(d, "x", what), y=_int(d, "y", what), is_destroyed=_bool(d, "is_destroyed", what),
            stock_wood=_int(d, "stock_wood", what, 0), stock_metal=_int(d, "stock_metal", what, 0),
            stock_gold=_int(d, "stock_gold", what, 0),
            buildings=tuple(BuildingData.from_dict(item) for item in _list(d, "buildings", what)),
        )


@dataclass(frozen=True)
class MapData:
    width: int
    height: int
    max_units: int
    terrain_types: tuple[tuple[int, ...], ...]     # [y][x]
    resource_amounts: tuple[tuple[int, ...], ...]  # [y][x], остаток ресурса ландшафта

    _KEYS = ("width", "height", "max_units", "terrain_types", "resource_amounts")

    def to_dict(self) -> dict:
        return {
            "width": self.width, "height": self.height, "max_units": self.max_units,
            "terrain_types": [list(row) for row in self.terrain_types],
            "resource_amounts": [list(row) for row in self.resource_amounts],
        }

    @classmethod
    def from_dict(cls, raw: Any) -> "MapData":
        what = "map"
        d = _obj(raw, what, cls._KEYS)
        width = _int(d, "width", what, 1, MAX_MAP_SIDE)
        height = _int(d, "height", what, 1, MAX_MAP_SIDE)
        return cls(
            width=width, height=height, max_units=_int(d, "max_units", what, 1),
            terrain_types=_grid(d, "terrain_types", what, width, height),
            resource_amounts=_grid(d, "resource_amounts", what, width, height),
        )


@dataclass(frozen=True)
class NeutralObjectData:
    type: str
    x: int
    y: int
    is_used: bool
    charges: int

    _KEYS = ("type", "x", "y", "is_used", "charges")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "NeutralObjectData":
        what = "neutral_object"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            type=_str(d, "type", what, NEUTRAL_TYPES), x=_int(d, "x", what), y=_int(d, "y", what),
            is_used=_bool(d, "is_used", what), charges=_int(d, "charges", what, 0),
        )


@dataclass(frozen=True)
class GameProgressData:
    current_research: str | None
    research_progress: float
    production_queue: tuple[str, ...]
    turn_number: int
    active_missions: tuple[str, ...]
    next_unit_id: int      # счётчики ID, чтобы после загрузки новые ID не совпали со старыми
    next_building_id: int

    _KEYS = ("current_research", "research_progress", "production_queue", "turn_number",
             "active_missions", "next_unit_id", "next_building_id")

    def to_dict(self) -> dict:
        return {
            "current_research": self.current_research,
            "research_progress": self.research_progress,
            "production_queue": list(self.production_queue),
            "turn_number": self.turn_number,
            "active_missions": list(self.active_missions),
            "next_unit_id": self.next_unit_id,
            "next_building_id": self.next_building_id,
        }

    @classmethod
    def from_dict(cls, raw: Any) -> "GameProgressData":
        what = "progress"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            current_research=_opt_str(d, "current_research", what),
            research_progress=_number(d, "research_progress", what, 0),
            production_queue=_str_tuple(d, "production_queue", what),
            turn_number=_int(d, "turn_number", what, 0),
            active_missions=_str_tuple(d, "active_missions", what),
            next_unit_id=_int(d, "next_unit_id", what, 0),
            next_building_id=_int(d, "next_building_id", what, 0),
        )
import math
from dataclasses import dataclass
from typing import Any

UNIT_STATES = ("active", "destroyed")
NEUTRAL_TYPES = ("treasure_chest", "trap", "altar", "energy_source")
MAX_MAP_SIDE = 200

def _obj(value: Any, what: str, keys: tuple[str, ...]) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{what}: ожидался объект")
    missing = [key for key in keys if key not in value]
    if missing:
        raise ValueError(f"{what}: нет полей {missing}")
    extra = [key for key in value if key not in keys]
    if extra:
        raise ValueError(f"{what}: неизвестные поля {extra}")
    return value


def _int(d: dict, key: str, what: str, minimum: int | None = None, maximum: int | None = None) -> int:
    value = d[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{what}.{key}: ожидалось целое число")
    if minimum is not None and value < minimum:
        raise ValueError(f"{what}.{key}: значение {value} меньше {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{what}.{key}: значение {value} больше {maximum}")
    return value


def _number(d: dict, key: str, what: str, minimum: float | None = None) -> int | float:
    value = d[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{what}.{key}: ожидалось конечное число")
    if minimum is not None and value < minimum:
        raise ValueError(f"{what}.{key}: значение {value} меньше {minimum}")
    return value


def _str(d: dict, key: str, what: str, allowed: tuple[str, ...] | None = None) -> str:
    value = d[key]
    if not isinstance(value, str):
        raise ValueError(f"{what}.{key}: ожидалась строка")
    if allowed is not None and value not in allowed:
        raise ValueError(f"{what}.{key}: недопустимое значение {value!r}")
    return value


def _opt_str(d: dict, key: str, what: str) -> str | None:
    if d[key] is None:
        return None
    return _str(d, key, what)


def _bool(d: dict, key: str, what: str) -> bool:
    if not isinstance(d[key], bool):
        raise ValueError(f"{what}.{key}: ожидалось true/false")
    return d[key]


def _list(d: dict, key: str, what: str) -> list:
    if not isinstance(d[key], list):
        raise ValueError(f"{what}.{key}: ожидался список")
    return d[key]


def _str_tuple(d: dict, key: str, what: str) -> tuple[str, ...]:
    items = _list(d, key, what)
    if not all(isinstance(item, str) for item in items):
        raise ValueError(f"{what}.{key}: ожидался список строк")
    return tuple(items)


def _grid(d: dict, key: str, what: str, width: int, height: int) -> tuple[tuple[int, ...], ...]:
    rows = _list(d, key, what)
    if len(rows) != height:
        raise ValueError(f"{what}.{key}: ожидалось {height} строк, получено {len(rows)}")
    result = []
    for row in rows:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError(f"{what}.{key}: каждая строка должна содержать {width} значений")
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in row):
            raise ValueError(f"{what}.{key}: ожидались неотрицательные целые числа")
        result.append(tuple(row))
    return tuple(result)


@dataclass(frozen=True)
class UnitData:
    unit_id: int
    type: str
    health: int
    attack: int
    armor: int
    x: int
    y: int
    current_order: str
    action_points: int
    state: str
    can_heal: bool | None

    _KEYS = ("unit_id", "type", "health", "attack", "armor", "x", "y",
             "current_order", "action_points", "state", "can_heal")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "UnitData":
        what = "unit"
        d = _obj(raw, what, cls._KEYS)
        can_heal = d["can_heal"]
        if can_heal is not None and not isinstance(can_heal, bool):
            raise ValueError(f"{what}.can_heal: ожидалось true/false/null")
        return cls(
            unit_id=_int(d, "unit_id", what, 0), type=_str(d, "type", what),
            health=_int(d, "health", what, 0), attack=_int(d, "attack", what, 0),
            armor=_int(d, "armor", what, 0), x=_int(d, "x", what), y=_int(d, "y", what),
            current_order=_str(d, "current_order", what),
            action_points=_int(d, "action_points", what, 0),
            state=_str(d, "state", what, UNIT_STATES), can_heal=can_heal,
        )


@dataclass(frozen=True)
class BuildingData:
    building_id: int
    type: str
    health: int
    x: int
    y: int
    level: int
    build_progress: float
    resource: int

    _KEYS = ("building_id", "type", "health", "x", "y", "level", "build_progress", "resource")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "BuildingData":
        what = "building"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            building_id=_int(d, "building_id", what, 0), type=_str(d, "type", what),
            health=_int(d, "health", what, 0), x=_int(d, "x", what), y=_int(d, "y", what),
            level=_int(d, "level", what, 1),
            build_progress=_number(d, "build_progress", what, 0),
            resource=_int(d, "resource", what),
        )


@dataclass(frozen=True)
class BaseData:
    health: float
    defense_level: int
    max_units: int
    current_units: int
    wood: int
    metal: int
    gold: int
    energy: int
    x: int
    y: int
    is_destroyed: bool
    stock_wood: int
    stock_metal: int
    stock_gold: int
    buildings: tuple[BuildingData, ...]

    _KEYS = ("health", "defense_level", "max_units", "current_units", "wood", "metal", "gold",
             "energy", "x", "y", "is_destroyed", "stock_wood", "stock_metal", "stock_gold", "buildings")

    def to_dict(self) -> dict:
        result = {key: getattr(self, key) for key in self._KEYS if key != "buildings"}
        result["buildings"] = [building.to_dict() for building in self.buildings]
        return result

    @classmethod
    def from_dict(cls, raw: Any) -> "BaseData":
        what = "base"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            health=_number(d, "health", what, 0), defense_level=_int(d, "defense_level", what, 0),
            max_units=_int(d, "max_units", what, 0), current_units=_int(d, "current_units", what, 0),
            wood=_int(d, "wood", what, 0), metal=_int(d, "metal", what, 0),
            gold=_int(d, "gold", what, 0), energy=_int(d, "energy", what, 0),
            x=_int(d, "x", what), y=_int(d, "y", what), is_destroyed=_bool(d, "is_destroyed", what),
            stock_wood=_int(d, "stock_wood", what, 0), stock_metal=_int(d, "stock_metal", what, 0),
            stock_gold=_int(d, "stock_gold", what, 0),
            buildings=tuple(BuildingData.from_dict(item) for item in _list(d, "buildings", what)),
        )


@dataclass(frozen=True)
class MapData:
    width: int
    height: int
    max_units: int
    terrain_types: tuple[tuple[int, ...], ...]
    resource_amounts: tuple[tuple[int, ...], ...]

    _KEYS = ("width", "height", "max_units", "terrain_types", "resource_amounts")

    def to_dict(self) -> dict:
        return {
            "width": self.width, "height": self.height, "max_units": self.max_units,
            "terrain_types": [list(row) for row in self.terrain_types],
            "resource_amounts": [list(row) for row in self.resource_amounts],
        }

    @classmethod
    def from_dict(cls, raw: Any) -> "MapData":
        what = "map"
        d = _obj(raw, what, cls._KEYS)
        width = _int(d, "width", what, 1, MAX_MAP_SIDE)
        height = _int(d, "height", what, 1, MAX_MAP_SIDE)
        return cls(
            width=width, height=height, max_units=_int(d, "max_units", what, 1),
            terrain_types=_grid(d, "terrain_types", what, width, height),
            resource_amounts=_grid(d, "resource_amounts", what, width, height),
        )


@dataclass(frozen=True)
class NeutralObjectData:
    type: str
    x: int
    y: int
    is_used: bool
    charges: int

    _KEYS = ("type", "x", "y", "is_used", "charges")

    def to_dict(self) -> dict:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_dict(cls, raw: Any) -> "NeutralObjectData":
        what = "neutral_object"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            type=_str(d, "type", what, NEUTRAL_TYPES), x=_int(d, "x", what), y=_int(d, "y", what),
            is_used=_bool(d, "is_used", what), charges=_int(d, "charges", what, 0),
        )


@dataclass(frozen=True)
class GameProgressData:
    current_research: str | None
    research_progress: float
    production_queue: tuple[str, ...]
    turn_number: int
    active_missions: tuple[str, ...]
    next_unit_id: int
    next_building_id: int

    _KEYS = ("current_research", "research_progress", "production_queue", "turn_number",
             "active_missions", "next_unit_id", "next_building_id")

    def to_dict(self) -> dict:
        return {
            "current_research": self.current_research,
            "research_progress": self.research_progress,
            "production_queue": list(self.production_queue),
            "turn_number": self.turn_number,
            "active_missions": list(self.active_missions),
            "next_unit_id": self.next_unit_id,
            "next_building_id": self.next_building_id,
        }

    @classmethod
    def from_dict(cls, raw: Any) -> "GameProgressData":
        what = "progress"
        d = _obj(raw, what, cls._KEYS)
        return cls(
            current_research=_opt_str(d, "current_research", what),
            research_progress=_number(d, "research_progress", what, 0),
            production_queue=_str_tuple(d, "production_queue", what),
            turn_number=_int(d, "turn_number", what, 0),
            active_missions=_str_tuple(d, "active_missions", what),
            next_unit_id=_int(d, "next_unit_id", what, 0),
            next_building_id=_int(d, "next_building_id", what, 0),
        )
