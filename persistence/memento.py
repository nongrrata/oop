import json
from dataclasses import dataclass, replace
from persistence.data import UnitData, BaseData, MapData, NeutralObjectData, GameProgressData
from persistence.errors import SaveFileError
from persistence.save_format import ENCODING, FORMAT_VERSION, compute_crc32

_TOP_KEYS = ("version", "units", "base", "map", "neutral_objects", "progress")


def _reject_constant(name: str):
    raise ValueError(f"недопустимое значение {name}")


@dataclass(frozen=True)
class GameMemento:
    """Неизменяемый снимок игры (Memento): только данные, без ссылок на живые объекты."""
    units_data: tuple[UnitData, ...]
    base_data: BaseData
    map_data: MapData
    neutral_objects_data: tuple[NeutralObjectData, ...]
    game_progress_data: GameProgressData
    version: int = FORMAT_VERSION
    checksum: int = 0

    @classmethod
    def create(cls, units_data, base_data, map_data, neutral_objects_data, game_progress_data) -> "GameMemento":
        draft = cls(tuple(units_data), base_data, map_data, tuple(neutral_objects_data), game_progress_data)
        return replace(draft, checksum=compute_crc32(draft.to_body()))

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "units": [unit.to_dict() for unit in self.units_data],
            "base": self.base_data.to_dict(),
            "map": self.map_data.to_dict(),
            "neutral_objects": [obj.to_dict() for obj in self.neutral_objects_data],
            "progress": self.game_progress_data.to_dict(),
        }

    def to_body(self) -> bytes:
        """Каноническое тело файла: UTF-8 JSON, отсортированные ключи, без пробелов."""
        text = json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
        return text.encode(ENCODING)

    @classmethod
    def from_body(cls, body: bytes) -> "GameMemento":
        try:
            raw = json.loads(body.decode(ENCODING), parse_constant=_reject_constant)
        except ValueError as error:  # UnicodeDecodeError и JSONDecodeError - потомки ValueError
            raise SaveFileError(f"Тело файла не является корректным JSON: {error}") from error
        try:
            return cls.from_dict(raw, compute_crc32(body))
        except ValueError as error:
            raise SaveFileError(f"Неверная структура сохранения: {error}") from error

    @classmethod
    def from_dict(cls, raw: dict, checksum: int) -> "GameMemento":
        if not isinstance(raw, dict):
            raise ValueError("корневой элемент должен быть объектом")
        missing = [key for key in _TOP_KEYS if key not in raw]
        extra = [key for key in raw if key not in _TOP_KEYS]
        if missing or extra:
            raise ValueError(f"корень: нет полей {missing}, лишние поля {extra}")
        version = raw["version"]
        if isinstance(version, bool) or version != FORMAT_VERSION:
            raise ValueError(f"версия в теле ({version!r}) не совпадает с {FORMAT_VERSION}")
        if not isinstance(raw["units"], list) or not isinstance(raw["neutral_objects"], list):
            raise ValueError("units и neutral_objects должны быть списками")
        return cls(
            units_data=tuple(UnitData.from_dict(item) for item in raw["units"]),
            base_data=BaseData.from_dict(raw["base"]),
            map_data=MapData.from_dict(raw["map"]),
            neutral_objects_data=tuple(NeutralObjectData.from_dict(item) for item in raw["neutral_objects"]),
            game_progress_data=GameProgressData.from_dict(raw["progress"]),
            version=version,
            checksum=checksum,
        )
import json
from dataclasses import dataclass, replace
from persistence.data import UnitData, BaseData, MapData, NeutralObjectData, GameProgressData
from persistence.errors import SaveFileError
from persistence.save_format import ENCODING, FORMAT_VERSION, compute_crc32

_TOP_KEYS = ("version", "units", "base", "map", "neutral_objects", "progress")

def _reject_constant(name: str):
    raise ValueError(f"недопустимое значение {name}")

@dataclass(frozen=True)
class GameMemento:
    units_data: tuple[UnitData, ...]
    base_data: BaseData
    map_data: MapData
    neutral_objects_data: tuple[NeutralObjectData, ...]
    game_progress_data: GameProgressData
    version: int = FORMAT_VERSION
    checksum: int = 0

    @classmethod
    def create(cls, units_data, base_data, map_data, neutral_objects_data, game_progress_data) -> "GameMemento":
        draft = cls(tuple(units_data), base_data, map_data, tuple(neutral_objects_data), game_progress_data)
        return replace(draft, checksum=compute_crc32(draft.to_body()))

    def to_dict(self) -> dict:
        return {
            "version": self.version,
            "units": [unit.to_dict() for unit in self.units_data],
            "base": self.base_data.to_dict(),
            "map": self.map_data.to_dict(),
            "neutral_objects": [obj.to_dict() for obj in self.neutral_objects_data],
            "progress": self.game_progress_data.to_dict(),
        }

    def to_body(self) -> bytes:
        text = json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
        return text.encode(ENCODING)

    @classmethod
    def from_body(cls, body: bytes) -> "GameMemento":
        try:
            raw = json.loads(body.decode(ENCODING), parse_constant=_reject_constant)
        except ValueError as error:
            raise SaveFileError(f"Тело файла не является корректным JSON: {error}") from error
        try:
            return cls.from_dict(raw, compute_crc32(body))
        except ValueError as error:
            raise SaveFileError(f"Неверная структура сохранения: {error}") from error

    @classmethod
    def from_dict(cls, raw: dict, checksum: int) -> "GameMemento":
        if not isinstance(raw, dict):
            raise ValueError("корневой элемент должен быть объектом")
        missing = [key for key in _TOP_KEYS if key not in raw]
        extra = [key for key in raw if key not in _TOP_KEYS]
        if missing or extra:
            raise ValueError(f"корень: нет полей {missing}, лишние поля {extra}")
        version = raw["version"]
        if isinstance(version, bool) or version != FORMAT_VERSION:
            raise ValueError(f"версия в теле ({version!r}) не совпадает с {FORMAT_VERSION}")
        if not isinstance(raw["units"], list) or not isinstance(raw["neutral_objects"], list):
            raise ValueError("units и neutral_objects должны быть списками")
        return cls(
            units_data=tuple(UnitData.from_dict(item) for item in raw["units"]),
            base_data=BaseData.from_dict(raw["base"]),
            map_data=MapData.from_dict(raw["map"]),
            neutral_objects_data=tuple(NeutralObjectData.from_dict(item) for item in raw["neutral_objects"]),
            game_progress_data=GameProgressData.from_dict(raw["progress"]),
            version=version,
            checksum=checksum,
        )
