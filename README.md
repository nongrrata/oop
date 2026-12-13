# Подсистема логирования: паттерны «Адаптер» и «Прокси»

К консольной стратегии добавлена подсистема логирования игровых событий. Пользователь выбирает, куда писать лог (отдельное окно терминала, файл или никуда) и в каком формате (текст, JSON, CSV), прямо во время игры командами `set_logger` и `set_format`. В работе применены два структурных паттерна:

| Паттерн | Тип | Где реализован | Роль в проекте |
|---|---|---|---|
| Адаптер (Adapter) | структурный | `TextFormatter`, `JsonFormatter`, `CsvFormatter` | приводят событие `LogEvent` и API стандартных модулей `json` и `csv` к единому интерфейсу `ILogFormatter` |
| Прокси (Proxy) | структурный | `LoggingProxy` | единая точка входа для логов: подменяет логгер и формат на лету, пока игровые классы держат одну и ту же ссылку |

Вспомогательно используются «Нулевой объект» (`NullLogger`) и фабричная функция `create_formatter`.

---

## 1. Архитектура

### 1.1. Общая схема

Игровые классы создают событие и отдают его прокси. Прокси передаёт его текущему логгеру, логгер форматирует событие форматтером и пишет в приёмник.

```mermaid
flowchart LR
    G["Игровые классы<br/>GameFacade, GameMediator,<br/>Unit, Base, CombatSystem,<br/>NeutralObject, Terrain"] -->|"info / alert / error<br/>(LogEvent)"| P[LoggingProxy]
    P -->|log| L{Текущий логгер}
    L --> N[NullLogger<br/>ничего не пишет]
    L --> C[ConsoleLogger]
    L --> F[FileLogger]
    C -->|print| W["Отдельное окно<br/>терминала (FIFO)"]
    F -->|"with open(...)"| D[(Файл)]
    FM[ILogFormatter<br/>Text / Json / Csv] -.->|format| C
    FM -.->|format| F
    P -.->|"set_formatter<br/>(передаёт формат)"| FM
```

Команды управления проходят по существующей цепочке обязанностей и меняют состояние прокси:

```mermaid
flowchart LR
    U([set_logger / set_format]) --> H[Цепочка Handler]
    H --> SH[SetLoggerHandler<br/>SetFormatHandler]
    SH --> SC[SetLoggerCommand<br/>SetFormatCommand]
    SC --> F[GameFacade<br/>set_logger / set_format]
    F --> P[LoggingProxy<br/>set_logger_from_string<br/>set_formatter_from_string]
```

### 1.2. Структура каталогов (новое и изменённое)

```
game_logging/                  # новый пакет (имя logging занято стандартной библиотекой)
├── __init__.py                # публичные имена пакета
├── log_event.py               # LogLevel, LogEvent
├── interfaces.py              # ILogger, ILogFormatter
├── formatters.py              # TextFormatter, JsonFormatter, CsvFormatter, create_formatter
├── loggers.py                 # NullLogger, ConsoleLogger, FileLogger
├── terminal.py                # TerminalWindow, ConsoleUnavailableError
├── proxy.py                   # LoggingProxy
├── serialization.py           # parse_unit, parse_base, parse_neutral
└── scenarios.py               # демонстрационные сценарии 1-4
commands/set_logger_command.py, commands/set_format_command.py
handlers/set_logger_handler.py, handlers/set_format_handler.py

изменены (только добавлены вызовы логирования):
main.py, game_facade.py, game_mediator.py, base.py, units/unit.py,
systems/combat_system.py, systems/unit_manager.py, neutral_object.py,
terrains/terrain.py, terrains/terrain_proxy.py, map/terrain_map.py
```

### 1.3. Команды управления

| Команда | Действие |
|---|---|
| `set_logger console` | лог в отдельное окно терминала |
| `set_logger file <путь>` | лог в файл (одна запись на строку) |
| `set_logger null` | логирование выключено |
| `set_format text` / `json` / `csv` | формат записей |

При ошибке (неизвестный тип, нет пути, нет графической сессии для окна) бросается исключение, игра показывает его в панели, а прежний логгер остаётся.

### 1.4. Что и откуда логируется

| Источник (`source`) | Где в коде | Уровни |
|---|---|---|
| `USER` | `GameFacade.process_input`: введённая команда и ошибка её выполнения | INFO, ERROR |
| `UNIT:<id>` | `Unit.move`, `Unit.take_damage`, `GameMediator.resolve_combat` (факт атаки) | INFO, ALERT при гибели |
| `BASE` | `GameMediator` (`setup_base`, `create_unit`, `produce_unit`, `build`, `start_research`), `Base` (`level_up`, `add_resources`, `take_damage`, `dispose`) | INFO, ALERT при гибели базы |
| `COMBAT` | `CombatSystem.calculate_damage` | INFO, ALERT при уничтожении цели |
| `ENV` | `NeutralObject.interact` (все четыре объекта), `Terrain.spend_resource`, `GameMediator.setup_map` | INFO |

Примеры одной и той же записи во всех форматах:

```
[2026-12-12T10:25:59] [ALERT] [COMBAT] юнит 8 (spearman) уничтожен юнитом 7
{"timestamp": "2026-12-12T10:25:59", "level": "ALERT", "source": "COMBAT", "message": "юнит 8 (spearman) уничтожен юнитом 7"}
2026-12-12T10:25:59;ALERT;COMBAT;юнит 8 (spearman) уничтожен юнитом 7
```

---

## 2. UML-диаграммы

### 2.1. Ядро подсистемы логирования

Имена полей на диаграммах даны в терминах задания (`formatter_`, `currentLogger_`, `path_`), в коде это `_formatter`, `_current_logger`, `_path`.

```mermaid
classDiagram
    class LogLevel {
        <<enumeration>>
        DEBUG
        INFO
        ALERT
        ERROR
    }
    class LogEvent {
        <<frozen dataclass>>
        +str timestamp
        +LogLevel level
        +str source
        +str message
        +get_current_timestamp()$ str
        +create(level, source, message)$ LogEvent
    }
    class ILogFormatter {
        <<interface>>
        +format(event) str
    }
    class TextFormatter {
        +format(event) str
    }
    class JsonFormatter {
        +format(event) str
    }
    class CsvFormatter {
        +format(event) str
    }
    class ILogger {
        <<interface>>
        +log(event)*
        +set_formatter(formatter)*
        +close()
        +debug(source, message)
        +info(source, message)
        +alert(source, message)
        +error(source, message)
    }
    class NullLogger {
        +log(event)
        +set_formatter(formatter)
    }
    class ConsoleLogger {
        -formatter_ ILogFormatter
        -window_ TerminalWindow
        +log(event)
        +set_formatter(formatter)
        +close()
    }
    class FileLogger {
        -path_ str
        -formatter_ ILogFormatter
        +log(event)
        +set_formatter(formatter)
    }
    class TerminalWindow {
        +stream
        +close()
    }
    class LoggingProxy {
        -currentLogger_ ILogger
        -formatter_ ILogFormatter
        +log(event)
        +set_logger(logger)
        +set_formatter(formatter)
        +set_logger_from_string(kind, path) str
        +set_formatter_from_string(kind) str
        +close()
    }

    LogEvent --> LogLevel
    ILogFormatter <|.. TextFormatter
    ILogFormatter <|.. JsonFormatter
    ILogFormatter <|.. CsvFormatter
    ILogger <|.. NullLogger
    ILogger <|.. ConsoleLogger
    ILogger <|.. FileLogger
    ILogger <|.. LoggingProxy
    ConsoleLogger --> TerminalWindow : пишет через print
    ConsoleLogger o--> ILogFormatter
    FileLogger o--> ILogFormatter
    LoggingProxy o--> ILogger : currentLogger_
    LoggingProxy o--> ILogFormatter : formatter_
    ILogger ..> LogEvent
    ILogFormatter ..> LogEvent
```

### 2.2. Интеграция в игровые классы

Каждый игровой класс держит ссылку на один и тот же `LoggingProxy` (поле `_game_logger`) и вызывает `info`, `alert` или `error`. Существующие связи классов проекта на диаграмме опущены.

```mermaid
classDiagram
    class LoggingProxy
    class GameFacade {
        -_game_logger LoggingProxy
        +set_logger(kind, path) str
        +set_format(kind) str
        +close_logger()
        +process_input(text)
    }
    class GameMediator {
        -_game_logger ILogger
    }
    class UnitManager {
        -_game_logger ILogger
    }
    class Unit {
        -_game_logger ILogger
        +set_logger(logger)
        +__str__() str
    }
    class Base {
        -_game_logger ILogger
        +__str__() str
    }
    class CombatSystem {
        -_game_logger ILogger
    }
    class TerrainMap {
        +set_logger(logger)
    }
    class TerrainProxy {
        +set_logger(logger)
    }
    class Terrain {
        -_game_logger ILogger
        +set_logger(logger)
    }
    class NeutralObject {
        -_game_logger ILogger
        +set_logger(logger)
        +__str__() str
    }
    class Handler {
        <<abstract>>
        +handle(cmd) str
    }
    class SetLoggerHandler
    class SetFormatHandler
    class Command {
        <<abstract>>
        +execute()
    }
    class SetLoggerCommand
    class SetFormatCommand

    GameFacade o--> LoggingProxy
    GameFacade --> GameMediator
    GameMediator o--> LoggingProxy : передаёт ссылку
    GameMediator *--> UnitManager
    GameMediator *--> CombatSystem
    GameMediator *--> Base
    GameMediator --> TerrainMap
    UnitManager --> Unit : set_logger
    TerrainMap --> TerrainProxy : set_logger
    TerrainMap --> NeutralObject : set_logger
    TerrainProxy --> Terrain : set_logger (делегирует)
    Handler <|-- SetLoggerHandler
    Handler <|-- SetFormatHandler
    Command <|-- SetLoggerCommand
    Command <|-- SetFormatCommand
    SetLoggerHandler ..> SetLoggerCommand : создаёт
    SetFormatHandler ..> SetFormatCommand : создаёт
    SetLoggerCommand --> GameFacade
    SetFormatCommand --> GameFacade
```

### 2.3. Прохождение события

```mermaid
sequenceDiagram
    participant U as Unit
    participant P as LoggingProxy
    participant L as ConsoleLogger
    participant F as JsonFormatter
    participant W as Окно терминала
    U->>P: info("UNIT:1", "swordsman переместился ...")
    Note over P: info() создаёт LogEvent<br/>и вызывает log(event)
    P->>L: log(event)
    L->>F: format(event)
    F-->>L: JSON-строка
    L->>W: print(строка, file=window.stream)
```

### 2.4. Смена логгера на лету

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant H as SetLoggerHandler
    participant C as SetLoggerCommand
    participant F as GameFacade
    participant P as LoggingProxy
    participant Old as Старый логгер
    participant New as ConsoleLogger
    U->>H: set_logger console
    H->>C: SetLoggerCommand(facade, "console", None).execute()
    C->>F: set_logger("console", None)
    F->>P: set_logger_from_string("console")
    P->>New: создаёт (открывается окно терминала)
    P->>New: set_formatter(formatter_)
    P->>Old: close()
    Note over P: currentLogger_ = New<br/>ссылка у всех клиентов прежняя
```

---

## 3. Паттерн «Адаптер» (Adapter)

### Назначение

Адаптер приводит интерфейс одного класса к интерфейсу, который ожидает клиент. Подсистеме нужно записывать одно и то же событие в разных форматах, а готовые инструменты для этого (`json.dumps`, `csv.writer`) имеют свои интерфейсы: они принимают словарь или список полей, а не `LogEvent`. Форматтеры скрывают эти различия за единым `ILogFormatter.format(event) -> str`.

### Реализация

| Роль | Класс |
|---|---|
| Целевой интерфейс (Target) | `ILogFormatter` |
| Клиент (Client) | `ConsoleLogger`, `FileLogger` |
| Адаптируемое (Adaptee) | событие `LogEvent`, модули `json` и `csv` |
| Адаптеры (Adapter) | `TextFormatter`, `JsonFormatter`, `CsvFormatter` |

```python
class JsonFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        return json.dumps(
            {"timestamp": event.timestamp, "level": event.level.value,
             "source": event.source, "message": event.message},
            ensure_ascii=False,
        )

class CsvFormatter(ILogFormatter):
    def format(self, event: LogEvent) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer, delimiter=";", lineterminator="")
        writer.writerow([event.timestamp, event.level.value,
                         self._clean(event.source), self._clean(event.message)])
        return buffer.getvalue()
```

- `JsonFormatter` превращает `LogEvent` в словарь для `json.dumps`, который сам экранирует кавычки, обратные слеши и управляющие символы в `source` и `message`.
- `CsvFormatter` превращает `LogEvent` в список полей и поток, которые ждёт `csv.writer`. Перед записью `;` и переводы строк в `source` и `message` заменяются пробелами.
- `TextFormatter` собирает строку f-строкой. Адаптируемого API у него нет, он входит в ту же иерархию ради единообразия: логгер не знает, какой именно формат ему передали.

Нужный адаптер создаёт фабричная функция `create_formatter("text" | "json" | "csv")`, для неизвестного формата она бросает `ValueError`.

### UML

```mermaid
classDiagram
    class ConsoleLogger {
        -formatter_ ILogFormatter
    }
    class FileLogger {
        -formatter_ ILogFormatter
    }
    class ILogFormatter {
        <<Target>>
        +format(event) str
    }
    class TextFormatter {
        <<Adapter>>
    }
    class JsonFormatter {
        <<Adapter>>
    }
    class CsvFormatter {
        <<Adapter>>
    }
    class json {
        <<Adaptee>>
        +dumps(dict) str
    }
    class csv {
        <<Adaptee>>
        +writer(stream)
    }
    class LogEvent

    ConsoleLogger --> ILogFormatter
    FileLogger --> ILogFormatter
    ILogFormatter <|.. TextFormatter
    ILogFormatter <|.. JsonFormatter
    ILogFormatter <|.. CsvFormatter
    JsonFormatter ..> json : использует
    CsvFormatter ..> csv : использует
    ILogFormatter ..> LogEvent
```

### Что даёт адаптер

- Логгеры не зависят от конкретного формата: смена формата не требует правок в `ConsoleLogger` и `FileLogger`.
- Новый формат добавляется новым классом и одной строкой в `create_formatter`.
- Детали экранирования (JSON, CSV) собраны в одном месте.

---

## 4. Паттерн «Прокси» (Proxy)

### Назначение

Прокси реализует тот же интерфейс, что и реальный объект, и стоит перед ним, управляя доступом. Игровые классы получают ссылку на `LoggingProxy` один раз при создании. Куда и в каком формате на самом деле идёт лог, решает прокси, и это можно менять во время игры, не трогая клиентов.

### Реализация

| Роль | Класс |
|---|---|
| Общий интерфейс (Subject) | `ILogger` |
| Реальные объекты (RealSubject) | `NullLogger`, `ConsoleLogger`, `FileLogger` |
| Прокси (Proxy) | `LoggingProxy` |
| Клиенты (Client) | `GameFacade`, `GameMediator`, `Unit`, `Base`, `CombatSystem`, `NeutralObject`, `Terrain` |

Прокси хранит текущий логгер (`currentLogger_`) и формат (`formatter_`) и делает то, чего не умеют реальные логгеры:

| Возможность | Как реализована |
|---|---|
| Подмена логгера на лету | `set_logger(logger)` меняет `currentLogger_` внутри прокси, поэтому все клиенты сразу пишут в новый логгер |
| Подмена формата на лету | `set_formatter(formatter)` сохраняет формат и передаёт его в текущий логгер |
| Формат переживает смену логгера | при `set_logger` новому логгеру передаётся сохранённый `formatter_` |
| Освобождение ресурсов | старый логгер получает `close()`: закрывается окно терминала |
| Управление строкой | `set_logger_from_string("console" / "file <путь>" / "null")` и `set_formatter_from_string(...)` для команд пользователя |
| Безопасная смена | при ошибке создания логгера исключение уходит наверх, а `currentLogger_` не меняется |

```python
def set_logger(self, logger: ILogger) -> None:
    logger.set_formatter(self._formatter)
    old = self._current_logger
    self._current_logger = logger
    if old is not logger:
        old.close()

def log(self, event: LogEvent) -> None:
    self._current_logger.log(event)
```

По типу это умный прокси с подменяемым объектом: он не просто пересылает вызов, а управляет временем жизни и настройкой реального логгера. `NullLogger` (нулевой объект) нужен, чтобы у прокси и клиентов всегда был валидный логгер и не требовались проверки на `None`.

### UML

```mermaid
classDiagram
    class Client {
        <<GameFacade, Unit, Base, ...>>
        -_game_logger
    }
    class ILogger {
        <<Subject>>
        +log(event)
        +set_formatter(formatter)
        +close()
    }
    class LoggingProxy {
        <<Proxy>>
        -currentLogger_ ILogger
        -formatter_ ILogFormatter
        +log(event)
        +set_logger(logger)
        +set_formatter(formatter)
        +set_logger_from_string(kind, path)
        +set_formatter_from_string(kind)
    }
    class NullLogger {
        <<RealSubject>>
    }
    class ConsoleLogger {
        <<RealSubject>>
    }
    class FileLogger {
        <<RealSubject>>
    }

    Client --> ILogger
    ILogger <|.. LoggingProxy
    ILogger <|.. NullLogger
    ILogger <|.. ConsoleLogger
    ILogger <|.. FileLogger
    LoggingProxy o--> ILogger : делегирует currentLogger_
```

### Что даёт прокси

- Клиенты не знают, куда идёт лог, и не меняются при смене логгера.
- Пользователь управляет логированием командами без перезапуска игры.
- Один объект отвечает за конфигурацию, поэтому формат и логгер не расходятся.

---

## 5. Отдельное окно терминала для консоли

Игра перерисовывает экран каждые 30 мс (`\033[H`), поэтому обычный `print()` в тот же терминал сразу затёрся бы. `ConsoleLogger` пишет в отдельное окно:

1. `TerminalWindow` создаёт временный именованный канал (FIFO) и запускает окно терминала с командой `cat <канал>`. На macOS это Terminal.app (`osascript`).
2. Конец записи открывается неблокирующим, затем `ConsoleLogger` пишет через обычный `print(..., file=window.stream, flush=True)`.
3. Если окно закрыли (`BrokenPipeError`) или канал переполнен, события пропускаются, игра не блокируется. Повторный `set_logger console` открывает новое окно.
4. `close()` закрывает канал: `cat` получает конец файла, окно закрывается само, временная папка удаляется.

Без графической сессии или без найденного терминала создание `ConsoleLogger` бросает `ConsoleUnavailableError`. Новое окно может забрать фокус, тогда нужно вернуться в окно игры.

---

## 6. Python: ссылки, копии и время жизни

- **Одна ссылка на всех.** `LoggingProxy` создаётся один раз в `build_game()` и передаётся по ссылке. Смена логгера меняет состояние внутри прокси (мутация), а не перепривязывает имя у клиентов, поэтому её видят все.
- **Логгер не копируется.** `ILogger` определяет `__copy__` и `__deepcopy__`, которые возвращают тот же объект. После `copy.deepcopy(units)` копии юнитов продолжают писать в общий логгер, а открытое окно и файл не дублируются.
- **Неизменяемое событие.** `LogEvent` это `frozen dataclass`: его безопасно передавать по ссылке без копирования.
- **Ресурсы.** `FileLogger` открывает файл на каждую запись через `with open(..., encoding="utf-8")`, поэтому файл закрывается и при исключении. Окно терминала закрывает `close()`, который вызывает прокси при смене логгера и `main()` в блоке `finally`. `__del__` не используется.
- **Строковое представление.** У `Unit`, `Base` и `NeutralObject` есть `__str__`, обратный разбор делают отдельные функции `parse_unit`, `parse_base`, `parse_neutral` из `serialization.py` (они возвращают неизменяемые снимки).

---

## 7. Запуск и проверка

```bash
python main.py                        # игра; в игре: set_logger console, set_format json, ...
python -m game_logging.scenarios      # сценарии 1-4
```

| Сценарий | Команды |
|---|---|
| 1. Консоль, текст | `set_logger console`, `set_format text`, `create unit swordsman at 3,3`, `move unit <id> to 5,5`, `attack unit <id> target <id>` |
| 2. Файл, JSON | `set_format json`, `set_logger file game_log.json`, `build barracks at 6,6` |
| 3. Выключить и включить | `set_logger null`, `create unit swordsman at 7,7`, `set_logger console`, `stats` |
| 4. Смена формата на лету | `set_format csv`, `collect unit <id> wood`, `set_format text`, `collect unit <id> wood |

