# Консольная стратегия: паттерны «Фасад», «Посредник», «Команда» и «Цепочка обязанностей»

Проект — консольная игра-стратегия: карта с ландшафтом, база, юниты, здания, ресурсы, бой. Управление происходит вводом текстовых команд. В работе показано совместное применение четырёх поведенческих и структурных паттернов проектирования:

| Паттерн | Тип | Где реализован | Роль в проекте |
|---|---|---|---|
| Фасад (Facade) | структурный | `GameFacade` | единая точка входа в игровую логику для клиента |
| Посредник (Mediator) | поведенческий | `GameMediator` | координация подсистем (юниты, здания, ресурсы, бой, карта, база) |
| Команда (Command) | поведенческий | `Command` и наследники | инкапсуляция игрового действия в объект |
| Цепочка обязанностей (Chain of Responsibility) | поведенческий | `Handler` и наследники | разбор строки ввода и выбор нужной команды |

---

## 1. Архитектура

### 1.1. Общая схема

Ввод пользователя проходит через четыре слоя. Каждый слой отвечает за своё и ничего не знает о деталях следующих.

```mermaid
flowchart LR
    U([Пользователь<br/>строка ввода]) --> F1[GameFacade<br/>process_input]
    F1 --> H[Цепочка обработчиков<br/>Handler]
    H -->|создаёт| C[Command]
    C -->|execute| F2[GameFacade<br/>методы действий]
    F2 --> M[GameMediator]
    M --> UM[UnitManager]
    M --> BM[BuildingManager]
    M --> RS[ResourceSystem]
    M --> CS[CombatSystem]
    M --> TM[TerrainMap]
    M --> B[Base]
```

Слои:

1. **Слой ввода (Chain of Responsibility)** — `Handler` и его наследники. Получают строку, проверяют, «их» ли это команда, разбирают и валидируют аргументы.
2. **Слой действий (Command)** — `Command` и наследники. Хранят параметры запроса и вызывают нужный метод фасада.
3. **Слой интерфейса к логике (Facade)** — `GameFacade`. Предоставляет простой набор операций (`create_unit`, `move_unit`, `attack` и т.д.), логирует их и после каждого действия обновляет здания.
4. **Слой координации (Mediator)** — `GameMediator`. Содержит правила взаимодействия подсистем между собой.

### 1.2. Структура каталогов (фрагмент)

```
.
├── base.py                   # Base — база игрока
├── game_mediator.py          # GameMediator
├── game_facade.py            # GameFacade
├── stats_scopes.py           # StatsScopes (UNITS, BUILDINGS, RESOURCES, ALL)
├── neutral_object.py         # нейтральные объекты (TreasureChest и др.)
├── commands/
│   ├── command.py            # Command (абстрактная)
│   ├── create_unit_command.py
│   ├── move_unit_command.py
│   └── ...                   # остальные команды
├── handlers/
│   ├── handler.py            # Handler (абстрактный)
│   ├── create_handler.py
│   ├── move_handler.py
│   └── ...                   # остальные обработчики
├── systems/                  # UnitManager, ResourceSystem, CombatSystem, BuildingManager
├── map/                      # TerrainMap и клетки
├── units/                    # юниты (в т.ч. MedicArcher)
└── buildings/                # здания (BuildingType, госпиталь, казарма, лаборатория)
```

### 1.3. Поддерживаемые действия

Каждому игровому действию соответствует связка «обработчик → команда → метод фасада → метод посредника».

| Действие | Обработчик | Команда | Метод фасада | Метод посредника |
|---|---|---|---|---|
| Создание юнита | `CreateHandler` | `CreateUnitCommand` | `create_unit` | `create_unit` |
| Перемещение юнита | `MoveHandler` | `MoveUnitCommand` | `move_unit` | `move_unit` |
| Атака | `AttackHandler` | `AttackCommand` | `attack` | `resolve_combat` |
| Строительство здания | `BuildHandler` | `BuildCommand` | `build` | `build` |
| Сбор ресурсов | `CollectHandler` | `CollectResourceCommand` | `collect_resourse` | `collect_resource` |
| Распределение ресурсов | `DistributeHandler` | `DistributeResourceCommand` | `distribute_resourses` | `distribute_resource` |
| Лечение | `HealHandler` | `HealCommand` | `heal` | `heal_unit` |
| Создание юнита через казарму | `ProduceHandler` | `ProduceUnitCommand` | `produce_unit` | `produce_unit` |
| Исследование технологии | `ResearchHandler` | `ResearchCommand` | `research` | `start_research` |
| Показ статистики | `StatsHandler` | `StatsCommand` | `get_stats` | `stats` |

> Все обработчики и команды устроены одинаково: обработчик разбирает строку и создаёт команду, команда вызывает метод фасада. Ниже подробно разобраны `CreateHandler`/`CreateUnitCommand` и `MoveHandler`/`MoveUnitCommand` — остальные им аналогичны.

---

## 2. Паттерн «Фасад» (Facade)

### Назначение

Предоставить простой единый интерфейс к сложной подсистеме. Клиентский код (команды) не работает напрямую с `UnitManager`, `TerrainMap`, `BuildingManager` и прочими классами — он видит только `GameFacade`.

### Реализация

`GameFacade` (`game_facade.py`) принимает `GameMediator` в конструкторе и предоставляет по одному методу на каждое игровое действие. Помимо делегирования посреднику фасад добавляет единообразное поведение вокруг каждого вызова:

- логирование выполненного действия;
- вызов `update_buildings()` после каждого действия — так «тикает» игровое время для зданий (строительство, производство, исследования);
- хранение результата последней статистики (`last_stats`, `clear_last_stats`).

Кроме того, фасад является точкой входа для ввода: метод `process_input` передаёт строку первому обработчику цепочки, который задаётся через `set_first_handler`.

### UML

```mermaid
classDiagram
    class GameFacade {
        -GameMediator _mediator
        -Handler _first_handler
        -list _last_stats
        +terrain_map
        +last_stats
        +clear_last_stats()
        +set_first_handler(handler)
        +create_unit(unit_type, pos)
        +move_unit(unit_id, new_pos)
        +attack(attacker_id, target_id)
        +collect_resourse(unit_id, resource)
        +heal(healler_id, target_id)
        +build(building_type, pos)
        +research()
        +distribute_resourses(resource, amount, receiver)
        +produce_unit(unit_type)
        +get_stats(scope)
        +process_input(input_string)
    }

    class GameMediator {
        +create_unit(type, pos)
        +move_unit(unit_id, new_pos)
        +resolve_combat(attacker_id, target_id)
        +collect_resource(unit_id, resource)
        +heal_unit(healler_id, target_id)
        +build(building_type, pos)
        +start_research()
        +distribute_resource(resource, amount, receiver_id)
        +produce_unit(unit_type)
        +stats(scope)
        +update_buildings()
    }

    class Command {
        <<abstract>>
        #GameFacade _facade
        +execute()
    }

    class Handler {
        <<abstract>>
        #GameFacade _facade
        +handle(cmd)
    }

    Command ..> GameFacade : использует
    Handler ..> GameFacade : хранит ссылку
    GameFacade --> GameMediator : делегирует
    GameFacade --> Handler : первый в цепочке
```

### Что даёт фасад

- Команды зависят от одного класса, а не от десятка подсистем — их код минимален (одна строка в `execute`).
- Сквозное поведение (логирование, обновление зданий) сосредоточено в одном месте и не дублируется в командах.
- Внутреннее устройство игры можно менять, не затрагивая слой ввода и команд.

---

## 3. Паттерн «Посредник» (Mediator)

### Назначение

Убрать прямые связи между взаимодействующими объектами и сосредоточить логику их взаимодействия в одном объекте. Подсистемы не знают друг о друге — всю координацию выполняет посредник.

### Реализация

`GameMediator` (`game_mediator.py`) владеет подсистемами и согласовывает их работу:

| Подсистема | Ответственность |
|---|---|
| `TerrainMap` | клетки карты, ландшафт, размещение юнитов, зданий, базы и нейтральных объектов |
| `UnitManager` | создание, хранение и удаление юнитов |
| `BuildingManager` | строительство, казармы, лаборатории, производство |
| `ResourceSystem` | глобальные запасы ресурсов (дерево, металл, золото) |
| `CombatSystem` | расчёт урона |
| `Base` | база игрока: здоровье, уровень, ресурсы |

Примеры координации, которая не принадлежит ни одной подсистеме по отдельности:

- **Перемещение юнита (`move_unit`)** — посредник берёт юнита у `UnitManager`, клетки у `TerrainMap`, проверяет занятость клетки и проходимость ландшафта, учитывает скорость с модификатором ландшафта, переставляет юнита между клетками и вызывает `interact`.
- **Взаимодействие с нейтральным объектом (`interact`)** — при подборе сундука с сокровищами посредник начисляет золото через `notify_resource_collected`, которое обновляет и `ResourceSystem`, и `Base`.
- **Бой (`resolve_combat`)** — `CombatSystem` считает урон, а посредник через `notify_combat_resolved` определяет, что юнит погиб, и убирает его с карты (`notify_unit_destroyed`).
- **Исследование (`start_research`)** — лаборатория тратит ресурс, после чего посредник повышает уровень базы (`notify_research_completed`).
- **Производство юнита (`produce_unit`)** — посредник ищет свободную клетку у казармы на карте, запрашивает юнит у `BuildingManager`, списывает стоимость, регистрирует юнит в `UnitManager` и размещает его на карте.

Методы `notify_*` образуют интерфейс уведомлений посредника: через них события одной подсистемы приводят к реакции других.

### UML

```mermaid
classDiagram
    class GameMediator {
        -Base _base
        -TerrainMap _map
        -UnitManager _unit_manager
        -ResourceSystem _resource_system
        -CombatSystem _combat_system
        -BuildingManager _building_manager
        +setup_map(width, height, max_units)
        +setup_base(health, max_units, def_lvl, pos)
        +interact(unit_id)
        +create_unit(type, pos)
        +move_unit(unit_id, new_pos)
        +resolve_combat(attacker_id, target_id)
        +collect_resource(unit_id, resource)
        +heal_unit(healler_id, target_id)
        +build(building_type, pos)
        +start_research()
        +distribute_resource(resource, amount, receiver_id)
        +produce_unit(unit_type)
        +stats(scope)
        +update_buildings()
        +notify_resource_collected(resource, amount)
        +notify_unit_destroyed(unit_id)
        +notify_base_destroyed()
        +notify_combat_resolved(target_id)
        +notify_building_completed(building_id)
        +notify_research_completed()
    }

    class TerrainMap {
        +get_cell(pos)
        +place_unit_at(unit, pos)
        +find_resource(pos, resource)
        +find_free_cell(pos)
    }
    class UnitManager {
        +units
        +create_unit(type, pos)
        +get_unit_by_id(id)
        +add_unit(unit)
        +remove_unit(id)
    }
    class BuildingManager {
        +buildings
        +build_building(type, pos)
        +get_building_by_id(id)
        +get_barracks()
        +start_research()
        +produce_unit(unit_type)
        +remove_building(id)
    }
    class ResourceSystem {
        +wood
        +metal
        +gold
        +add_resources(resource, amount)
        +spend_resources(resource, amount)
        +get_resource(resource)
    }
    class CombatSystem {
        +calculate_damage(attacker, target)
    }
    class Base {
        +health
        +position
        +add_resources(resource, amount)
        +level_up()
    }

    GameMediator o-- TerrainMap
    GameMediator o-- UnitManager
    GameMediator o-- BuildingManager
    GameMediator o-- ResourceSystem
    GameMediator o-- CombatSystem
    GameMediator o-- Base
```

### Что даёт посредник

- Подсистемы слабо связаны: `CombatSystem` ничего не знает о карте, `ResourceSystem` — о базе.
- Сложные многошаговые сценарии (спавн, перемещение, бой, исследование) описаны в одном месте.
- Добавление новой подсистемы затрагивает посредника, а не все существующие классы.

---

## 4. Паттерн «Команда» (Command)

### Назначение

Инкапсулировать запрос как объект. Параметры действия сохраняются в самой команде, а выполнение откладывается до вызова `execute()`. Создание команды отделено от её исполнения.

### Реализация

- `Command` (`commands/command.py`) — абстрактный класс. Хранит ссылку на `GameFacade` (получатель, *Receiver*) и объявляет абстрактный метод `execute()`.
- Конкретные команды хранят параметры запроса и в `execute()` вызывают соответствующий метод фасада:

```python
class MoveUnitCommand(Command):
    def __init__(self, facade, unit_id, new_pos):
        super().__init__(facade)
        self._unit_id = unit_id
        self._new_pos = new_pos

    def execute(self):
        self._facade.move_unit(self._unit_id, self._new_pos)
```

- Роль *Client* выполняют обработчики цепочки: они разбирают ввод и создают нужную команду.
- Роль *Receiver* выполняет `GameFacade`.

### UML

```mermaid
classDiagram
    class Command {
        <<abstract>>
        #GameFacade _facade
        +execute()*
    }
    class CreateUnitCommand {
        -str _type
        -tuple _pos
        +execute()
    }
    class MoveUnitCommand {
        -int _unit_id
        -tuple _new_pos
        +execute()
    }
    class AttackCommand {
        -int _attacker_id
        -int _target_id
        +execute()
    }
    class BuildCommand {
        +execute()
    }
    class CollectResourceCommand {
        +execute()
    }
    class DistributeResourceCommand {
        +execute()
    }
    class HealCommand {
        +execute()
    }
    class ProduceUnitCommand {
        +execute()
    }
    class ResearchCommand {
        +execute()
    }
    class StatsCommand {
        +execute()
    }
    class GameFacade {
        +create_unit(unit_type, pos)
        +move_unit(unit_id, new_pos)
        +attack(attacker_id, target_id)
        +build(building_type, pos)
        +collect_resourse(unit_id, resource)
        +distribute_resourses(resource, amount, receiver)
        +heal(healler_id, target_id)
        +produce_unit(unit_type)
        +research()
        +get_stats(scope)
    }

    Command <|-- CreateUnitCommand
    Command <|-- MoveUnitCommand
    Command <|-- AttackCommand
    Command <|-- BuildCommand
    Command <|-- CollectResourceCommand
    Command <|-- DistributeResourceCommand
    Command <|-- HealCommand
    Command <|-- ProduceUnitCommand
    Command <|-- ResearchCommand
    Command <|-- StatsCommand
    Command --> GameFacade : receiver
```

### Что даёт команда

- Каждое действие — отдельный небольшой класс, добавление нового не меняет существующие (принцип открытости/закрытости).
- Запрос можно создать в одном месте, а выполнить в другом; при необходимости команды легко складывать в очередь, журналировать или расширить операцией отмены.
- Обработчики не знают, как именно выполняется действие, а фасад — откуда пришёл запрос.

---

## 5. Паттерн «Цепочка обязанностей» (Chain of Responsibility)

### Назначение

Передавать запрос по цепочке обработчиков, пока один из них не обработает его. Отправителю не нужно знать, какой именно обработчик отреагирует.

### Реализация

- `Handler` (`handlers/handler.py`) — базовый класс. Хранит ссылку на следующий обработчик (`_next`), метод `set_next()` возвращает переданный обработчик, поэтому цепочку можно собирать вызовами подряд. Метод `handle()` по умолчанию передаёт запрос дальше, а если следующего нет — возвращает `"Неизвестная команда"`.
- Конкретные обработчики (`CreateHandler`, `MoveHandler` и др.) переопределяют `handle()`:
  1. проверяют префикс команды (`cmd.startswith("create unit")`, `cmd.startswith("move unit")`);
  2. если команда «их» — разбирают аргументы, при ошибке возвращают сообщение и пишут в лог;
  3. при успешном разборе создают объект команды и вызывают `execute()`;
  4. если команда чужая — вызывают `super().handle(cmd)`, передавая запрос дальше.

Фрагмент `MoveHandler`:

```python
def handle(self, cmd: str) -> str:
    if cmd.startswith("move unit"):
        ...  # разбор «move unit <id> to <x>,<y>»
        return MoveUnitCommand(self._facade, unit_id, pos).execute()
    return super().handle(cmd)
```

Сборка цепочки:

```python
facade = GameFacade(GameMediator())
create = CreateHandler(facade)
move = MoveHandler(facade)
# ... остальные обработчики

create.set_next(move).set_next(...)   # set_next возвращает следующий элемент
facade.set_first_handler(create)

facade.process_input("move unit 1 to 3,4")
```

### UML

```mermaid
classDiagram
    class Handler {
        <<abstract>>
        -Handler _next
        #GameFacade _facade
        +set_next(nxt) Handler
        +handle(cmd) str
    }
    class CreateHandler {
        +handle(cmd) str
    }
    class MoveHandler {
        +handle(cmd) str
    }
    class AttackHandler {
        +handle(cmd) str
    }
    class BuildHandler {
        +handle(cmd) str
    }
    class CollectHandler {
        +handle(cmd) str
    }
    class DistributeHandler {
        +handle(cmd) str
    }
    class HealHandler {
        +handle(cmd) str
    }
    class ProduceHandler {
        +handle(cmd) str
    }
    class ResearchHandler {
        +handle(cmd) str
    }
    class StatsHandler {
        +handle(cmd) str
    }
    class GameFacade {
        -Handler _first_handler
        +set_first_handler(handler)
        +process_input(input_string)
    }

    Handler <|-- CreateHandler
    Handler <|-- MoveHandler
    Handler <|-- AttackHandler
    Handler <|-- BuildHandler
    Handler <|-- CollectHandler
    Handler <|-- DistributeHandler
    Handler <|-- HealHandler
    Handler <|-- ProduceHandler
    Handler <|-- ResearchHandler
    Handler <|-- StatsHandler
    Handler o--> Handler : _next
    GameFacade --> Handler : _first_handler
```

### Что даёт цепочка

- Нет громоздкого `if/elif` для разбора ввода: каждый обработчик отвечает только за свою команду.
- Новая команда добавляется созданием обработчика и включением его в цепочку.
- Порядок и состав цепочки настраиваются при сборке, без изменения самих обработчиков.
- Некорректный ввод и неизвестные команды обрабатываются единообразно.

---

## 6. Совместная работа паттернов

Диаграмма последовательности для команды `move unit 1 to 3,4`:

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant F as GameFacade
    participant CH as CreateHandler
    participant MH as MoveHandler
    participant C as MoveUnitCommand
    participant M as GameMediator
    participant UM as UnitManager
    participant TM as TerrainMap

    User->>F: process_input("move unit 1 to 3,4")
    F->>CH: handle(cmd)
    Note over CH: префикс «create unit» не подходит
    CH->>MH: super().handle(cmd)
    Note over MH: префикс «move unit» подходит,<br/>аргументы разобраны
    MH->>C: создание MoveUnitCommand(facade, 1, (3, 4))
    MH->>C: execute()
    C->>F: move_unit(1, (3, 4))
    F->>M: move_unit(1, (3, 4))
    M->>UM: get_unit_by_id(1)
    M->>TM: get_cell(позиции)
    Note over M: проверка занятости клетки,<br/>проходимости ландшафта и скорости
    M->>TM: перенос юнита между клетками
    M->>M: interact(1)
    F->>M: update_buildings()
    F-->>User: результат
```

Распределение ответственности:

| Вопрос | Кто отвечает |
|---|---|
| Какая это команда и корректны ли аргументы? | Цепочка обработчиков |
| Что нужно сделать? | Объект команды |
| Какой простой интерфейс у игры? | Фасад |
| Как подсистемы согласованно выполняют действие? | Посредник |

Ошибки игровой логики (занятая клетка, непроходимый ландшафт, нехватка скорости или ресурсов) выбрасываются посредником как `RuntimeError` и поднимаются через фасад и команду до слоя ввода.

---

## 7. Демонстрация сценариев

Необходимые сценарии демонстрируются **непосредственным вводом команд** в консоль. Все сценарии протестированы и работают.

Примеры формата команд:

```text
create unit <тип_юнита> at <x>,<y>
move unit <id_юнита> to <x>,<y>
```

Пример сеанса:

```text
> create unit archer at 2,3
> move unit 1 to 3,4
```

Для остальных действий (атака, строительство зданий, сбор ресурсов, распределение ресурсов, лечение, создание юнитов через казарму, исследование технологии, показ статистики) формат ввода аналогичен: ключевые слова команды, затем аргументы. Неверные аргументы приводят к сообщению об ошибке, неизвестная команда — к ответу «Неизвестная команда».

---

## 8. Итоги

- **Фасад** скрывает сложную игровую логику за простым интерфейсом и добавляет сквозное поведение.
- **Посредник** держит подсистемы независимыми и собирает сложные сценарии в одном месте.
- **Команда** превращает каждое действие в самостоятельный объект.
- **Цепочка обязанностей** отделяет разбор ввода от остальной логики и позволяет расширять набор команд без правки существующего кода.

Вместе они образуют расширяемую архитектуру: для нового игрового действия достаточно добавить метод посредника и фасада, класс команды и обработчик, подключив его в цепочку.
