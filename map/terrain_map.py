from map.cell import Cell
from terrains.terrain_factories import RandomTerrainFactory
from terrains.terrain_proxy import TerrainProxy
from neutral_object import NeutralObject
from neutral_obj_factories import RandomNeutralObjFactory
import sys
from game_logging import ILogger

class TerrainMapIterator:
    def __init__(self, terrain_map: "TerrainMap"):
        self._terrain_map = terrain_map
        self._index_i = 0
        self._index_j = 0

    def __iter__(self):
        return TerrainMapIterator(self)

    def __next__(self):
        if self._index_i >= self._terrain_map.height:
            raise StopIteration
        cell = self._terrain_map.get_cell((self._index_i, self._index_j))
        self._index_j += 1
        if self._index_j >= self._terrain_map.width:
            self._index_i += 1
            self._index_j = 0
        return cell

class TerrainMap:
    def __init__(self, width, height, max_units):
        if width <= 0 or width > 50:
            raise ValueError("Недопустимая величина ширины поля")
        self._width = width
        if height <= 0 or height > 30:
            raise ValueError("Недопустимая величина высоты поля")
        self._height = height
        if max_units <= 0 or max_units > width * height // 2:
            raise ValueError("Недопустимое максимальное количество существ")
        self._max_units = max_units
        self._terrain_factory = RandomTerrainFactory()
        self._neutral_obj_factory = RandomNeutralObjFactory()
        self._cells = [
            [Cell((i, j), TerrainProxy(self._terrain_factory.create()), self._neutral_obj_factory.create())
            for i in range(1, width + 1)]
            for j in range(1, height + 1)
        ]

    def _in_bounds(self, pos) -> bool:
        x, y = pos
        return 1 <= x <= self._width and 1 <= y <= self._height

    def get_cell(self, pos) -> Cell:
        if not self._in_bounds(pos):
            raise ValueError("Вне поля")
        x, y = pos
        return self._cells[y - 1][x - 1]

    def set_logger(self, logger: ILogger):
        for row in self._cells:
            for cell in row:
                cell.terrain.set_logger(logger)
                if cell.neutral is not None:
                    cell.neutral.set_logger(logger)

    def place_unit_at(self, unit, pos):
        self.get_cell(pos).place_unit(unit)

    def get_neutral_obj_at(self, pos) -> NeutralObject:
        return self.get_cell(pos).neutral

    def place_neutral_obj_at(self, neutral, pos):
        self.get_cell(pos).set_neutral(neutral)

    def find_resource(self, unit_pos: tuple[int, int], resource: str) -> tuple[int, int]:
        x, y = unit_pos
        max_radius = max(self._height, self._width) // 2 + 1
        for i in range(1, max_radius):
            for dx in range(-i, i + 1):
                cx, cy = x + dx, y - i
                if self._in_bounds((cx, cy)):
                    cell = self.get_cell((cx, cy))
                    if cell.terrain.resource is not None and cell.terrain.resource.value == resource and not cell.terrain.is_empty:
                        return (cx, cy)
                cx, cy = x + dx, y + i
                if self._in_bounds((cx, cy)):
                    cell = self.get_cell((cx, cy))
                    if cell.terrain.resource is not None and cell.terrain.resource.value == resource and not cell.terrain.is_empty:
                        return (cx, cy)
                        
            for dy in range(-i + 1, i):
                cx, cy = x - i, y + dy
                if self._in_bounds((cx, cy)):
                    cell = self.get_cell((cx, cy))
                    if cell.terrain.resource is not None and cell.terrain.resource.value == resource and not cell.terrain.is_empty:
                        return (cx, cy)
                cx, cy = x + i, y + dy
                if self._in_bounds((cx, cy)):
                    cell = self.get_cell((cx, cy))
                    if cell.terrain.resource is not None and cell.terrain.resource.value == resource and not cell.terrain.is_empty:
                        return (cx, cy)

    def find_free_cell(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        x, y = pos
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                cx, cy = x + dx, y + dy
                if self._in_bounds((cx, cy)):
                    cell = self.get_cell((cx, cy))
                    if cell.is_unit_free():
                        return (cx, cy)
        return None

    def deep_copy(self) -> "TerrainMap":
        new_terrain_map = TerrainMap(self._width, self._height, self._max_units)
        for i in range(self._height):
            for j in range(self._width):
                cell = self._cells[i][j]
                new_cell = new_terrain_map._cells[i][j]
                new_cell._terrain = cell.terrain.clone()
                if cell.unit is not None:
                    new_cell._unit = cell.unit.clone()
                if cell.neutral is not None:
                    new_cell._neutral = cell.neutral.clone()
                if cell.building is not None:
                    new_cell._building = cell.building.clone()
        return new_terrain_map

    @property
    def width(self): return self._width

    @property
    def height(self): return self._height

    @property
    def size(self): return self._width * self._height

    def symbol(self, cell: Cell) -> str:
        if cell.base:
            return cell.base.symbol()
        elif cell.building:
            return cell.building.symbol()
        elif cell.unit:
            return cell.unit.symbol()
        elif cell.neutral:
            return cell.neutral.symbol()
        else:
            return cell.terrain.symbol()

    def render(self, stats: list[str], input_buffer: str = "") -> None:
        if not sys.stdout.isatty():
            return

        sys.stdout.write("\033[H")

        COLORS = {
            "*": "\033[32m",
            "#": "\033[38;2;0;100;0m",
            "^": "\033[38;5;240m",
            "|": "\033[37m",
            "+": "\033[31m",
            "&": "\033[35m",
            "$": "\033[38;2;255;215;0m",
            "_": "\033[38;2;139;69;19m",
            "%": "\033[38;5;208m"
        }
        RESET = "\033[0m"
        WALL_COLOR = "\033[90m"
        CELL_W = 4

        lines = []
        raw_top = "X X" + "   X" * (self._width - 1) + " X"
        lines.append(f"{WALL_COLOR}{raw_top}{RESET}")
        
        for y in range(1, self._height + 1):
            row_parts = [f"{WALL_COLOR}X{RESET}"]
            for x in range(1, self._width + 1):
                cell = self.get_cell((x, y))
                sym = self.symbol(cell)
                padded = f"{sym:^{CELL_W}}"
                color = COLORS.get(sym, "")
                if color and sym:
                    padded = padded.replace(sym, f"{color}{sym}{RESET}", 1)
                row_parts.append(padded)
            row_parts[-1] = row_parts[-1][:-1]
            row_parts.append(f"{WALL_COLOR}X{RESET}")
            lines.append("".join(row_parts))
            
        lines.append(f"{WALL_COLOR}{raw_top}{RESET}")

        map_width = len(raw_top)
        
        final_output = []
        
        for i in range(max(len(lines), len(stats))):
            map_line = lines[i] if i < len(lines) else ""
            stat_line = stats[i] if i < len(stats) else ""
            
            if map_line:
                final_output.append(f"{map_line}  |  {stat_line}\033[K")
            else:
                final_output.append(f"{' ' * map_width}  |  {stat_line}\033[K")

        final_output.append(f"\033[K\033[1;33m>>> \033[0m{input_buffer}")

        sys.stdout.write("\n".join(final_output))
        sys.stdout.flush()