"""The missions of the scarred land."""
from .land import here
from .missions import Goal, Mission, built, cleared_part, done, gained
from .missions_works import healthy


def salvaged(town):
    """kg which were taken from the ruins."""
    return sum(town.whole) - sum(town.holding)


def corridors(town):
    """How many of the closed ways are open."""
    return sum(town.zones.states[number] == "open" for number in here.CORRIDORS)


MISSIONS = (
    Mission("understand", (Goal("zones_known", 5, lambda town: town.zones.known), Goal("first_path", 40, lambda town: town.road.metres, "m"), Goal("safe_water", 1, done("filter")))),
    Mission("access", (Goal("corridors", 2, corridors), Goal("village_way", 120, lambda town: town.road.metres, "m"))),
    Mission("farms", (Goal("inspected", 3, lambda town: len(town.machines.searched)), Goal("old_barn", 1, done("old_barn")), Goal("forge", 1, done("forge")), Goal("salvaged", 200, salvaged, "kg"))),
    Mission("hurt_soil", (Goal("mapped", 800, lambda town: town.soil.area, "m2"), Goal("removed", 70, lambda town: town.soil.removed, "percent"), Goal("washed", 200, done("washed"), "kg"), Goal("ground_healthy", 600, healthy, "m2"))),
    Mission("wounds", (Goal("slopes_held", 250, lambda town: town.slopes.area, "m2"), Goal("filled", 40, lambda town: town.craters.filled, "m3"), Goal("memory_kept", 1, lambda town: int(town.zones.remembered), "count", True))),
    Mission("water_again", (Goal("spring", 4, lambda town: len(town.lake.opened)), Goal("outflow", 100, lambda town: 100 * len(town.lake.firm) / len(here.OUTLET), "percent"), Goal("water_out", 70, lambda town: 100 * town.lake.quality, "percent", True))),
    Mission("open_meadows", (Goal("meadow_back", 2500, lambda town: gained(town)[0], "m2", True), Goal("flowers", 2, lambda town: town.habitat.kinds, "count", True), Goal("ways", 2, lambda town: town.habitat.ways, "count", True))),
    Mission("village", (Goal("school", 1, done("school")), Goal("beds", 8, lambda town: town.arrivals.beds - len(here.BEDS)), Goal("harvest", 60, done("harvested"), "kg"))),
    Mission("memory", (Goal("trail_laid", 80, lambda town: town.trail.metres, "m"), Goal("lookout", 1, built("lookout")), Goal("species", 4, lambda town: len(town.animals.present), "count", True))),
    Mission("given_back", (Goal("zones_settled", 5, lambda town: town.zones.settled, "count", True), Goal("around_gone", 90, cleared_part, "percent"), Goal("water_kept", 5, lambda town: town.lake.best, "days", True),
                           Goal("needs", 5, lambda town: town.meals.fed, "days", True))))
