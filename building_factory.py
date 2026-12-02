from buildings.building import BuildingType, Building
from buildings.barracks import Barracks
from buildings.hospital import Hospital
from buildings.laboratory import Laboratory

class BuildingFactory:
    def build(self, type: BuildingType, pos: tuple[int, int]) -> Building:
        if type == BuildingType.BARRACKS:
            return Barracks(75, pos)
        elif type == BuildingType.HOSPITAL:
            return Hospital(75, pos)
        elif type == BuildingType.LABORATORY:
            return Laboratory(75, pos)
        else:
            raise RuntimeError(f"Неизвестный тип здания: {type}")