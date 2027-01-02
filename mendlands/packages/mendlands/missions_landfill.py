"""The missions of the mountain of waste."""
from .land import here
from .missions import Goal, Mission, built, cleared, cleared_part, done, gained
from .missions_works import apart
from .waste_places import secured


def pollution_gone(town):
    """Percent of the pollution of the landfill which cannot move any more: what left the mountain, without what still lies around."""
    loose = sum(item.kg for item in town.items if item.loose and item.kind == "soiled_earth")
    return max(0., town.mountain.gone - 100 * loose / (.06 * here.MOUNTAIN_KG))


def wild(town):
    """Butterflies and birds: how many of both are back."""
    return sum(name in town.animals.present for name in ("insects", "birds"))


MISSIONS = (
    Mission("survey", (Goal("sides", 4, lambda town: len(town.mountain.known)), Goal("black_water", 2, lambda town: len(town.ditches.found)), Goal("camp_clean", 150, cleared, "kg"))),
    Mission("flows", (Goal("sorted_flows", 500, done("sorted"), "kg"), Goal("stocks_apart", 3, apart), Goal("vault", 1, built("vault")))),
    Mission("capacity", (Goal("hauler", 1, done("hauler")), Goal("hauled", 2000, lambda town: town.machines.hauler.carried, "kg"), Goal("buffers", 2, built("storage")))),
    Mission("intercept", (Goal("ditches", 2, lambda town: town.ditches.held), Goal("outflow", 100, lambda town: 100 * len(town.lake.firm) / len(here.OUTLET), "percent"),
                          Goal("no_leak", 3, lambda town: town.ditches.calm, "days", True))),
    Mission("every_matter", (Goal("sorted_all", 3000, done("sorted"), "kg"), Goal("composter", 1, built("composter")), Goal("compost", 200, done("compost"), "kg"))),
    Mission("lower", (Goal("half_gone", 60, lambda town: town.mountain.gone, "percent"), Goal("hauled_more", 6000, lambda town: town.machines.hauler.carried, "kg"),
                      Goal("covered", 400, lambda town: town.mountain.area, "m2"))),
    Mission("leftovers", (Goal("secured", 80, secured, "percent", True),)),
    Mission("new_relief", (Goal("mountain_gone", 90, lambda town: town.mountain.gone, "percent"), Goal("around_gone", 90, cleared_part, "percent"), Goal("earth_moved", 60, lambda town: town.machines.moved, "m3"))),
    Mission("welcome", (Goal("meadow_landfill", 2500, lambda town: gained(town)[0], "m2", True), Goal("wet_ground", 800, lambda town: town.habitat.wet, "m2", True),
                        Goal("insects_birds", 2, wild, "count", True), Goal("lookout", 1, built("lookout")))),
    Mission("loop", (Goal("pollution_gone", 75, pollution_gone, "percent", True), Goal("water_kept", 5, lambda town: town.lake.best, "days", True),
                     Goal("steady", 5, lambda town: town.industry.steady, "days", True), Goal("tidy_works", 2, done("taken_down")))))
