import re
import sys
from main import build_game, set_units_info

def _run(facade, commands: list[str]) -> None:
    for command in commands:
        try:
            result = facade.process_input(command)
        except Exception as error:
            result = f"ошибка: {error}"
        print(f"> {command}\n    {result}")

def _unit_ids(facade) -> list[int]:
    return [int(re.match(r"id: (\d+)", line).group(1)) for line in facade.get_stats("units")]

def scenario_1_console_text(facade) -> None:
    _run(facade, ["set_logger console", "set_format text",
                  "create unit swordsman at 3,3", "create unit spearman at 4,3"])
    attacker, target = _unit_ids(facade)[-2:]
    _run(facade, [f"move unit {attacker} to 5,5", f"attack unit {attacker} target {target}"])

def scenario_2_file_json(facade) -> None:
    _run(facade, ["set_format json", "set_logger file game_log.json", "build barracks at 6,6"])

def scenario_3_off_and_on(facade) -> None:
    _run(facade, ["set_logger null", "create unit swordsman at 7,7",
                  "set_logger console", "stats"])

def scenario_4_switch_format(facade) -> None:
    _run(facade, ["set_logger console", "create unit swordsman at 3,4"])
    unit = _unit_ids(facade)[-1]
    _run(facade, ["set_format csv", f"collect unit {unit} wood",
                  "set_format text", f"collect unit {unit} wood"])

SCENARIOS = [scenario_1_console_text, scenario_2_file_json,
             scenario_3_off_and_on, scenario_4_switch_format]

def main() -> None:
    set_units_info()
    for number, scenario in enumerate(SCENARIOS, start=1):
        print(f"\n=== Сценарий {number}: {scenario.__doc__} ===")
        facade = build_game()
        try:
            scenario(facade)
            if sys.stdin.isatty():
                input("Enter для продолжения...")
        finally:
            facade.close_logger()

if __name__ == "__main__":
    main()