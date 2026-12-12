import re
from dataclasses import dataclass

@dataclass(frozen=True)
class UnitSnapshot:
    id: int
    type: str
    health: int
    max_health: int
    position: tuple[int, int]

@dataclass(frozen=True)
class BaseSnapshot:
    health: float
    def_lvl: int
    position: tuple[int, int]
    wood: int
    metal: int
    gold: int

@dataclass(frozen=True)
class NeutralSnapshot:
    kind: str
    symbol: str

_UNIT_RE = re.compile(r"^Unit\(id=(\d+), type=(\w+), hp=(\d+)/(\d+), pos=\((\d+), (\d+)\)\)$")
_BASE_RE = re.compile(
    r"^Base\(hp=([\d.]+), def_lvl=(\d+), pos=\((\d+), (\d+)\), wood=(\d+), metal=(\d+), gold=(\d+)\)$"
)
_NEUTRAL_RE = re.compile(r"^(\w+)\(symbol=(.)\)$")

def parse_unit(text: str) -> UnitSnapshot:
    match = _UNIT_RE.match(text.strip())
    if match is None:
        raise ValueError(f"Не удалось разобрать юнита: {text!r}")
    uid, kind, hp, max_hp, x, y = match.groups()
    return UnitSnapshot(int(uid), kind, int(hp), int(max_hp), (int(x), int(y)))

def parse_base(text: str) -> BaseSnapshot:
    match = _BASE_RE.match(text.strip())
    if match is None:
        raise ValueError(f"Не удалось разобрать базу: {text!r}")
    hp, lvl, x, y, wood, metal, gold = match.groups()
    return BaseSnapshot(float(hp), int(lvl), (int(x), int(y)), int(wood), int(metal), int(gold))

def parse_neutral(text: str) -> NeutralSnapshot:
    match = _NEUTRAL_RE.match(text.strip())
    if match is None:
        raise ValueError(f"Не удалось разобрать нейтральный объект: {text!r}")
    return NeutralSnapshot(*match.groups())