"""The halls of the plant. Once one is inspected, kits and arms give it a second life: a part of it opens on the yard,
which is a place of the camp like the others: a mechanical workshop, a recycling centre, or beds and a kitchen."""
from .engines import Engine
from .land import here

HALLS = {"machine_hall": "mechanic", "sorting_hall": "recycler", "lodging_hall": "quarters", "old_mill": "mill", "old_barn": "storage", "forge": "mechanic", "school": "quarters"}      # kind of the ruin: that of the place
BEDS = 10               # of the lodging hall


class Hall(Engine):
    effort, away, stays = 420, 9.5, True
    needs = 3

    def __init__(self, town, name):
        self.name = name
        super().__init__(town)

    @property
    def spot(self):
        return here.ANNEXES[self.name][:2]

    def start(self):
        from .workshop import new_place
        self.town.records["halls"] += 1
        self.town.records[self.name] += 1
        self.town.yard.add(new_place(HALLS[self.name], *here.ANNEXES[self.name]))
        self.town.machines.news = self.name + "_runs", 0


class Panels(Engine):
    """The solar field of the plant: as much as a roof of ours, once it is repaired."""
    name = "old_panels"
    needs, effort, away = 1, 140, 3.4
    stays = True

    def start(self):
        self.town.records["panels"] += 1
        self.town.machines.news = "old_panels_runs", 0


def halls(town):
    """Those of the land, none elsewhere."""
    from .mill import OldMill
    return [OldMill(town) if name == "old_mill" else Hall(town, name) for name in here.ANNEXES]
