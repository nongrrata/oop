"""Демонстрационные сценарии сохранения/загрузки (лабораторная №5).

Запуск: python save_scenarios.py
"""
import os
import random
import re
import tempfile
from main import build_game, set_units_info

MAP_WIDTH, MAP_HEIGHT = 12, 17  # как в main.build_game()

def _clear_neutrals(facade) -> None:
    # Убираем случайные нейтральные объекты, чтобы сценарии были воспроизводимыми.
    for y in range(1, MAP_HEIGHT + 1):
        for x in range(1, MAP_WIDTH + 1):
            facade.terrain_map.get_cell((x, y)).take_neutral()

def _new_game():
    facade = build_game()
    _clear_neutrals(facade)
    return facade

def _run(facade, commands: list[str]) -> None:
    for command in commands:
        try:
            result = facade.process_input(command)
        except Exception as error:
            result = f"ОШИБКА: {error}"
        print(f"> {command}\n    {result}")

def _show(facade, scope: str = "units") -> None:
    for line in facade.get_stats(scope):
        print(f"    {line}")

def _unit_ids(facade) -> list[int]:
    return [int(re.match(r"id: (\d+)", line).group(1)) for line in facade.get_stats("units")]

def scenario_1_save(path: str) -> None:
    print("\n=== Сценарий 1: сохранение текущего состояния ===")
    facade = _new_game()
    _run(facade, ["create unit swordsman at 5,5"])
    unit = _unit_ids(facade)[-1]
    _run(facade, [f"move unit {unit} to 9,9", f"save {path}"])
    _show(facade)
    print(f"    размер файла: {os.path.getsize(path)} байт; заголовок:")
    with open(path, "r", encoding="utf-8") as file:
        for _ in range(3):
            print("      " + file.readline().rstrip())

def scenario_2_load(path: str) -> None:
    print("\n=== Сценарий 2: загрузка сохранённого состояния (в новой игре) ===")
    facade = _new_game()
    print("  до загрузки юнитов:", len(facade.get_stats("units")))
    _run(facade, [f"load {path}", "stats units"])
    _show(facade)

def scenario_3_corrupted(path: str) -> None:
    print("\n=== Сценарий 3: загрузка повреждённого файла ===")
    broken = path + ".broken"
    with open(path, "rb") as file:
        data = bytearray(file.read())
    data[-20] ^= 0x01  # портим один бит в теле
    with open(broken, "wb") as file:
        file.write(data)
    facade = _new_game()
    _run(facade, ["create unit spearman at 2,2"])
    before = facade.get_stats("units")
    _run(facade, [f"load {broken}"])
    print("  состояние не изменилось:", facade.get_stats("units") == before)

def scenario_4_mid_game(directory: str) -> None:
    print("\n=== Сценарий 4: сохранение посреди игры и продолжение ===")
    mid = os.path.join(directory, "mid.sav")
    facade = _new_game()
    _run(facade, ["create unit swordsman at 3,3", "create unit spearman at 4,3"])
    first, second = _unit_ids(facade)[-2:]
    _run(facade, [f"save {mid}", f"attack unit {first} target {second}"])
    _show(facade)
    _run(facade, [f"load {mid}"])
    _show(facade)

def main() -> None:
    random.seed(7)
    set_units_info()
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "game1.sav")
        scenario_1_save(path)
        scenario_2_load(path)
        scenario_3_corrupted(path)
        scenario_4_mid_game(directory)

if __name__ == "__main__":
    main()
import os
import random
import re
import tempfile
from main import build_game, set_units_info

MAP_WIDTH, MAP_HEIGHT = 12, 17  # как в main.build_game()

def _clear_neutrals(facade) -> None:
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            facade.terrain_map.get_cell((x, y)).take_neutral()

def _new_game():
    facade = build_game()
    _clear_neutrals(facade)
    return facade

def _run(facade, commands: list[str]) -> None:
    for command in commands:
        try:
            result = facade.process_input(command)
        except Exception as error:
            result = f"ОШИБКА: {error}"
        print(f"> {command}\n    {result}")

def _show(facade, scope: str = "units") -> None:
    for line in facade.get_stats(scope):
        print(f"    {line}")

def _unit_ids(facade) -> list[int]:
    return [int(re.match(r"id: (\d+)", line).group(1)) for line in facade.get_stats("units")]

def scenario_1_save(path: str) -> None:
    print("\n=== Сценарий 1: сохранение текущего состояния ===")
    facade = _new_game()
    _run(facade, ["create unit swordsman at 5,5"])
    unit = _unit_ids(facade)[-1]
    _run(facade, [f"move unit {unit} to 10,10", f"save {path}"])
    _show(facade)
    print(f"    размер файла: {os.path.getsize(path)} байт; заголовок:")
    with open(path, "r", encoding="utf-8") as file:
        for _ in range(3):
            print("      " + file.readline().rstrip())

def scenario_2_load(path: str) -> None:
    print("\n=== Сценарий 2: загрузка сохранённого состояния (в новой игре) ===")
    facade = _new_game()
    print("  до загрузки юнитов:", len(facade.get_stats("units")))
    _run(facade, [f"load {path}", "stats units"])
    _show(facade)

def scenario_3_corrupted(path: str) -> None:
    print("\n=== Сценарий 3: загрузка повреждённого файла ===")
    broken = path + ".broken"
    with open(path, "rb") as file:
        data = bytearray(file.read())
    data[-20] ^= 0x01
    with open(broken, "wb") as file:
        file.write(data)
    facade = _new_game()
    _run(facade, ["create unit spearman at 2,2"])
    before = facade.get_stats("units")
    _run(facade, [f"load {broken}"])
    print("  состояние не изменилось:", facade.get_stats("units") == before)

def scenario_4_mid_game(directory: str) -> None:
    print("\n=== Сценарий 4: сохранение посреди игры и продолжение ===")
    mid = os.path.join(directory, "mid.sav")
    facade = _new_game()
    _run(facade, ["create unit swordsman at 3,3", "create unit spearman at 4,3"])
    first, second = _unit_ids(facade)[-2:]
    _run(facade, [f"save {mid}", f"attack unit {first} target {second}"])
    _show(facade)
    _run(facade, [f"load {mid}"])
    _show(facade)

def main() -> None:
    random.seed(7)
    set_units_info()
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "game1.sav")
        scenario_1_save(path)
        scenario_2_load(path)
        scenario_3_corrupted(path)
        scenario_4_mid_game(directory)

if __name__ == "__main__":
    main()
