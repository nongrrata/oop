from building import BuildingType, Building

class Laboratory(Building):
    def __init__(self, health, position):
        super().__init__(BuildingType.LABORATORY, health, position)

    def update(self):
        self._build_progress += 0.25

    def produce(self):
        if not self.is_completed:
            raise RuntimeError("Лаборатория еще не готова для исследования")
        self._mediator.notify_research_completed()

    def symbol(self):
        if not self.is_completed():
            return "%"
        return "L"