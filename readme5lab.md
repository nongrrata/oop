# Лабораторная №5. Сохранение и загрузка (Memento)

## Команды

| Команда | Действие |
|---|---|
| `save <файл>` | сохранить полное состояние игры (в любой момент) |
| `load <файл>` | проверить файл и полностью заменить текущее состояние |

Обе команды - обычные обработчики цепочки обязанностей (`SaveHandler`, `LoadHandler` -> `SaveCommand`, `LoadCommand` -> `GameFacade.save_game/load_game`). Операции пишутся в лог с источниками `SAVE` и `LOAD`.

## Архитектура

```mermaid
classDiagram
    class GameMediator
    class GameEngine {
        +create_memento() GameMemento
        +restore(memento)
    }
    class GameMemento {
        <<frozen>>
        units_data
        base_data
        map_data
        neutral_objects_data
        game_progress_data
        version
        checksum
        +to_body() bytes
        +from_body(bytes)$ GameMemento
    }
    class GameSaver { +save(engine, filename) GameMemento }
    class GameLoader { +load(filename) GameMemento }
    class FileValidator {
        +validate_signature(file)$
        +validate_version(file)$
        +validate_checksum(file)$
        +read_body(filename)$ bytes
        +validate(filename)$ bool
    }
    class GameFacade { +save_game(filename) +load_game(filename) }
    class SaveCommand
    class LoadCommand
    GameMediator <|-- GameEngine
    GameEngine ..> GameMemento : создаёт / читает
    GameSaver ..> GameEngine : create_memento()
    GameSaver ..> GameMemento
    GameLoader ..> FileValidator : проверка до разбора
    GameLoader ..> GameMemento : создаёт
    GameFacade --> GameSaver
    GameFacade --> GameLoader
    GameFacade --> GameEngine : restore(memento)
    SaveCommand --> GameFacade
    LoadCommand --> GameFacade
```

* **GameEngine** (Originator) - наследник `GameMediator`; логика игры в `GameMediator` не менялась.
* **GameMemento** - frozen dataclass из frozen dataclass-ов и tuple: ссылок на живые объекты нет.
* **Атомарность загрузки**: `restore()` сначала строит новую карту, базу, менеджеры юнитов и зданий, проверяет согласованность (границы, дубли id, занятые клетки), и только потом одним блоком подставляет их. Счётчики id откатываются при ошибке.
* **Ресурсы**: файлы открываются через `with`; запись идёт во временный файл + `os.replace`, поэтому неудачное сохранение не портит прежний файл.

## Формат файла

```
GAME_SAVE_V1            <- сигнатура
VERSION 1               <- версия формата (целое)
CRC32 1a2b3c4d          <- CRC32 (zlib, 8 hex) по байтам тела
{"base":{...},...}      <- тело: JSON, UTF-8, ключи отсортированы, без пробелов
```

Проверки перед загрузкой: сигнатура -> версия -> CRC32 -> JSON -> структура и типы всех полей (`ValueError`/`SaveFileError`).

## Что сохраняется

| Категория | Содержимое |
|---|---|
| Юниты | id, тип, здоровье, атака, броня, позиция, приказ, очки действий, состояние (`active`/`destroyed`), `can_heal` у medic_archer |
| База | здоровье, уровень защиты, max/current units, ресурсы базы, общий склад (`ResourceSystem`), здания (id, тип, hp, позиция, уровень, прогресс постройки, ресурс) |
| Карта | размеры, `max_units`, код ландшафта каждой клетки (0 Plains, 1 Forest, 2 Hill, 3 Pathway), остаток ресурса ландшафта |
| Нейтральные объекты | тип, позиция, `is_used`, `charges` |
| Прогресс | текущее исследование и его прогресс, очередь производства, номер хода, активные миссии, счётчики id |

Поля, которых в игре нет (`current_order`, `action_points`, `energy`, `level`, `charges`, исследование/очередь/миссии), сохраняются нейтральными значениями, формат уже готов к их появлению. «Номер хода» - число вызовов `update_buildings()`.

## Сценарии и тесты

```
python save_scenarios.py                       # 4 демонстрационных сценария
python -m unittest discover -s tests -t .      # тесты
```
