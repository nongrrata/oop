import os
import re
import tempfile
import unittest
from dataclasses import replace

from main import build_game, set_units_info
from neutral_object import Altar, Trap
from strategies import DamageStrategy
from persistence import FileValidator, GameLoader, GameMemento, SaveFileError
from persistence.save_format import encode_file
from units.unit import Unit

WIDTH, HEIGHT = 12, 17


def new_facade():
    set_units_info()
    facade = build_game()
    for y in range(1, HEIGHT + 1):
        for x in range(1, WIDTH + 1):
            facade.terrain_map.get_cell((x, y)).take_neutral()
    return facade


def engine_of(facade):
    return facade._mediator


def unit_ids(facade):
    return [int(re.match(r"id: (\d+)", line).group(1)) for line in facade.get_stats("units")]


class SaveLoadTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = os.path.join(self._dir.name, "game.sav")
        self.facade = new_facade()
        f = self.facade
        f.terrain_map.get_cell((4, 4)).set_neutral(Altar())
        f.terrain_map.get_cell((9, 9)).set_neutral(Trap(DamageStrategy()))
        f.process_input("create unit swordsman at 5,5")
        f.process_input("create unit medic_archer at 3,3")
        f.process_input("build barracks at 6,6")
        f.process_input("build laboratory at 7,7")
        a, b = unit_ids(f)[-2:]
        f.process_input(f"move unit {a} to 4,4")  # алтарь даёт бонус атаки
        f.process_input(f"attack unit {a} target {b}")

    def test_roundtrip_restores_every_category(self):
        engine = engine_of(self.facade)
        saved = engine.create_memento()
        self.facade.process_input(f"save {self.path}")
        stats_before = (self.facade.get_stats("units"), self.facade.get_stats("buildings"))

        self.facade.process_input("create unit spearman at 8,8")
        self.facade.process_input("build hospital at 2,2")
        self.facade.process_input(f"load {self.path}")

        restored = engine.create_memento()
        self.assertEqual(saved.units_data, restored.units_data)
        self.assertEqual(saved.map_data, restored.map_data)
        self.assertEqual(saved.neutral_objects_data, restored.neutral_objects_data)
        self.assertEqual(saved.game_progress_data, restored.game_progress_data)
        self.assertEqual(saved.base_data, restored.base_data)
        self.assertEqual(saved.checksum, restored.checksum)
        # stats вызывает update_buildings, поэтому сравниваем только после сверки снимков
        self.assertEqual(stats_before[0], self.facade.get_stats("units"))

    def test_loaded_cells_are_consistent_with_units(self):
        self.facade.process_input(f"save {self.path}")
        self.facade.process_input(f"load {self.path}")
        for unit in engine_of(self.facade)._unit_manager.units.values():
            self.assertIs(self.facade.terrain_map.get_cell(unit.position).unit, unit)

    def test_new_ids_do_not_collide_after_load(self):
        self.facade.process_input(f"save {self.path}")
        self.facade.process_input("create unit spearman at 8,8")
        self.facade.process_input(f"load {self.path}")
        before = set(unit_ids(self.facade))
        self.facade.process_input("create unit spearman at 8,8")
        after = set(unit_ids(self.facade))
        self.assertEqual(len(after - before), 1)
        self.assertEqual(len(after), len(before) + 1)

    def test_load_into_fresh_game(self):
        self.facade.process_input(f"save {self.path}")
        expected = self.facade.get_stats("units")
        other = new_facade()
        other.process_input(f"load {self.path}")
        self.assertEqual(other.get_stats("units"), expected)

    def test_corrupted_body_is_rejected_and_state_kept(self):
        self.facade.process_input(f"save {self.path}")
        with open(self.path, "rb") as file:
            data = bytearray(file.read())
        data[-10] ^= 0x01
        with open(self.path, "wb") as file:
            file.write(data)
        self.facade.process_input("create unit spearman at 8,8")
        before = engine_of(self.facade).create_memento()
        self.assertFalse(FileValidator.validate(self.path))
        with self.assertRaisesRegex(SaveFileError, "Контрольная сумма"):
            self.facade.process_input(f"load {self.path}")
        self.assertEqual(before, engine_of(self.facade).create_memento())

    def test_bad_signature_and_version(self):
        self.facade.process_input(f"save {self.path}")
        with open(self.path, "rb") as file:
            data = file.read()
        with open(self.path, "wb") as file:
            file.write(data.replace(b"GAME_SAVE_V1", b"GAME_SAVE_V9", 1))
        with self.assertRaisesRegex(SaveFileError, "сигнатура"):
            GameLoader().load(self.path)
        with open(self.path, "wb") as file:
            file.write(data.replace(b"VERSION 1", b"VERSION 2", 1))
        with self.assertRaisesRegex(SaveFileError, "версия"):
            GameLoader().load(self.path)

    def test_missing_file(self):
        with self.assertRaisesRegex(SaveFileError, "Не удалось прочитать"):
            GameLoader().load(os.path.join(self._dir.name, "nope.sav"))

    def test_valid_checksum_but_broken_structure(self):
        for body in (b"not json", b'{"version":1}', b'[]'):
            with open(self.path, "wb") as file:
                file.write(encode_file(1, body))
            with self.assertRaises(SaveFileError):
                GameLoader().load(self.path)

    def test_inconsistent_snapshot_does_not_change_state(self):
        engine = engine_of(self.facade)
        good = engine.create_memento()
        bad_unit = replace(good.units_data[0], x=99, y=99)
        bad = GameMemento.create([bad_unit] + list(good.units_data[1:]), good.base_data, good.map_data,
                                 good.neutral_objects_data, good.game_progress_data)
        counter = Unit.peek_next_id()
        with self.assertRaises(ValueError):
            engine.restore(bad)
        self.assertEqual(good, engine.create_memento())
        self.assertEqual(counter, Unit.peek_next_id())

    def test_save_does_not_leave_temp_file(self):
        self.facade.process_input(f"save {self.path}")
        self.assertEqual(os.listdir(self._dir.name), ["game.sav"])

    def test_handler_argument_errors(self):
        self.assertIn("Неверные аргументы", self.facade.process_input("save"))
        self.assertIn("Неверные аргументы", self.facade.process_input("load"))


if __name__ == "__main__":
    unittest.main()
import os
import re
import tempfile
import unittest
from dataclasses import replace

from main import build_game, set_units_info
from neutral_object import Altar, Trap
from strategies import DamageStrategy
from persistence import FileValidator, GameLoader, GameMemento, SaveFileError
from persistence.save_format import encode_file
from units.unit import Unit

WIDTH, HEIGHT = 12, 17


def new_facade():
    set_units_info()
    facade = build_game()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            facade.terrain_map.get_cell((x, y)).take_neutral()
    return facade


def engine_of(facade):
    return facade._mediator


def unit_ids(facade):
    return [int(re.match(r"id: (\d+)", line).group(1)) for line in facade.get_stats("units")]


class SaveLoadTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = os.path.join(self._dir.name, "game.sav")
        self.facade = new_facade()
        f = self.facade
        f.terrain_map.get_cell((4, 4)).set_neutral(Altar())
        f.terrain_map.get_cell((9, 9)).set_neutral(Trap(DamageStrategy()))
        f.process_input("create unit swordsman at 5,5")
        f.process_input("create unit medic_archer at 3,3")
        f.process_input("build barracks at 6,6")
        f.process_input("build laboratory at 7,7")
        a, b = unit_ids(f)[-2:]
        f.process_input(f"move unit {a} to 4,4")  # алтарь даёт бонус атаки
        f.process_input(f"attack unit {a} target {b}")

    def test_roundtrip_restores_every_category(self):
        engine = engine_of(self.facade)
        saved = engine.create_memento()
        self.facade.process_input(f"save {self.path}")
        stats_before = (self.facade.get_stats("units"), self.facade.get_stats("buildings"))

        self.facade.process_input("create unit spearman at 8,8")
        self.facade.process_input("build hospital at 2,2")
        self.facade.process_input(f"load {self.path}")

        restored = engine.create_memento()
        self.assertEqual(saved.units_data, restored.units_data)
        self.assertEqual(saved.map_data, restored.map_data)
        self.assertEqual(saved.neutral_objects_data, restored.neutral_objects_data)
        self.assertEqual(saved.game_progress_data, restored.game_progress_data)
        self.assertEqual(saved.base_data, restored.base_data)
        self.assertEqual(saved.checksum, restored.checksum)
        # stats вызывает update_buildings, поэтому сравниваем только после сверки снимков
        self.assertEqual(stats_before[0], self.facade.get_stats("units"))

    def test_loaded_cells_are_consistent_with_units(self):
        self.facade.process_input(f"save {self.path}")
        self.facade.process_input(f"load {self.path}")
        for unit in engine_of(self.facade)._unit_manager.units.values():
            self.assertIs(self.facade.terrain_map.get_cell(unit.position).unit, unit)

    def test_new_ids_do_not_collide_after_load(self):
        self.facade.process_input(f"save {self.path}")
        self.facade.process_input("create unit spearman at 8,8")
        self.facade.process_input(f"load {self.path}")
        before = set(unit_ids(self.facade))
        self.facade.process_input("create unit spearman at 8,8")
        after = set(unit_ids(self.facade))
        self.assertEqual(len(after - before), 1)
        self.assertEqual(len(after), len(before) + 1)

    def test_load_into_fresh_game(self):
        self.facade.process_input(f"save {self.path}")
        expected = self.facade.get_stats("units")
        other = new_facade()
        other.process_input(f"load {self.path}")
        self.assertEqual(other.get_stats("units"), expected)

    def test_corrupted_body_is_rejected_and_state_kept(self):
        self.facade.process_input(f"save {self.path}")
        with open(self.path, "rb") as file:
            data = bytearray(file.read())
        data[-10] ^= 0x01
        with open(self.path, "wb") as file:
            file.write(data)
        self.facade.process_input("create unit spearman at 8,8")
        before = engine_of(self.facade).create_memento()
        self.assertFalse(FileValidator.validate(self.path))
        with self.assertRaisesRegex(SaveFileError, "Контрольная сумма"):
            self.facade.process_input(f"load {self.path}")
        self.assertEqual(before, engine_of(self.facade).create_memento())

    def test_bad_signature_and_version(self):
        self.facade.process_input(f"save {self.path}")
        with open(self.path, "rb") as file:
            data = file.read()
        with open(self.path, "wb") as file:
            file.write(data.replace(b"GAME_SAVE_V1", b"GAME_SAVE_V9", 1))
        with self.assertRaisesRegex(SaveFileError, "сигнатура"):
            GameLoader().load(self.path)
        with open(self.path, "wb") as file:
            file.write(data.replace(b"VERSION 1", b"VERSION 2", 1))
        with self.assertRaisesRegex(SaveFileError, "версия"):
            GameLoader().load(self.path)

    def test_missing_file(self):
        with self.assertRaisesRegex(SaveFileError, "Не удалось прочитать"):
            GameLoader().load(os.path.join(self._dir.name, "nope.sav"))

    def test_valid_checksum_but_broken_structure(self):
        for body in (b"not json", b'{"version":1}', b'[]'):
            with open(self.path, "wb") as file:
                file.write(encode_file(1, body))
            with self.assertRaises(SaveFileError):
                GameLoader().load(self.path)

    def test_inconsistent_snapshot_does_not_change_state(self):
        engine = engine_of(self.facade)
        good = engine.create_memento()
        bad_unit = replace(good.units_data[0], x=99, y=99)
        bad = GameMemento.create([bad_unit] + list(good.units_data[1:]), good.base_data, good.map_data,
                                 good.neutral_objects_data, good.game_progress_data)
        counter = Unit.peek_next_id()
        with self.assertRaises(ValueError):
            engine.restore(bad)
        self.assertEqual(good, engine.create_memento())
        self.assertEqual(counter, Unit.peek_next_id())

    def test_save_does_not_leave_temp_file(self):
        self.facade.process_input(f"save {self.path}")
        self.assertEqual(os.listdir(self._dir.name), ["game.sav"])

    def test_handler_argument_errors(self):
        self.assertIn("Неверные аргументы", self.facade.process_input("save"))
        self.assertIn("Неверные аргументы", self.facade.process_input("load"))


if __name__ == "__main__":
    unittest.main()
