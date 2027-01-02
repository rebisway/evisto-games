"""The missions of the rust works."""
from .missions import Goal, Mission, built, cleared_part, done, gained
from .pollution import ACRE, CLEAN

SORTED_APART = 60       # kg of a kind in the storage areas for it to count
NEW = "board", "sand", "charcoal"       # what the camp makes from its waste
SIDE_BY_SIDE = 40       # kg of a kind which the belts have carried for it to count


def apart(town):
    """How many kinds of materials have a good stock in the storage areas."""
    held = {}
    for place in town.yard.stores:
        for kind, kg in place.held.items():
            held[kind] = held.get(kind, 0) + kg
    return sum(kg >= SORTED_APART for kind, kg in held.items() if kind != "mixed_waste")


def healthy(town):
    """m² of the soiled yard which are good again."""
    return ACRE * sum(town.soil.risk[number] <= CLEAN for number in town.soil.known)


def repaired(town):
    """Machines and the pump which run again, without the halls."""
    return town.records["machines"] + town.records["pump"] + town.records["panels"]


MISSIONS = (
    Mission("diagnosis", (Goal("inspected", 5, lambda town: len(town.machines.searched)), Goal("mapped", 1000, lambda town: town.soil.area, "m2"),
                          Goal("service_road", 100, lambda town: town.road.metres, "m"))),
    Mission("second_life", (Goal("machine_hall", 1, done("machine_hall")), Goal("four_kits", 4, done("kit")), Goal("repaired", 1, repaired))),
    Mission("power", (Goal("nominal", 10, lambda town: town.energy.nominal, "kw"), Goal("battery", 1, built("battery")), Goal("energy_used", 20, done("energy_used"), "kwh"))),
    Mission("sorting_line", (Goal("sorting_hall", 1, done("sorting_hall")), Goal("sorted_line", 1000, done("sorted"), "kg"), Goal("stocks_apart", 3, apart))),
    Mission("belts", (Goal("belt_metres", 40, lambda town: town.belts.metres, "m"), Goal("belt_kinds", 2, lambda town: sum(kg >= SIDE_BY_SIDE for kg in town.belts.carried.values())),
                      Goal("belt_carried", 300, lambda town: sum(town.belts.carried.values()), "kg"))),
    Mission("making", (Goal("new_materials", 100, lambda town: sum(town.records[kind] for kind in NEW), "kg"), Goal("eight_kits", 8, done("kit")), Goal("contract", 1, done("contracts")))),
    Mission("basins", (Goal("water_treated", 30, lambda town: town.industry.water, "m3"), Goal("water_out", 70, lambda town: 100 * town.lake.quality, "percent", True),
                       Goal("mud_away", 100, lambda town: town.industry.mud_away, "percent", True))),
    Mission("ground_back", (Goal("earth_treated", 500, done("treated"), "kg"), Goal("removed", 70, lambda town: town.soil.removed, "percent"), Goal("ground_healthy", 600, healthy, "m2"))),
    Mission("lodgings", (Goal("lodging_hall", 1, done("lodging_hall")), Goal("works_nursery", 1, built("nursery")), Goal("corridor", 1000, lambda town: sum(gained(town)), "m2", True),
                         Goal("trades", 2, lambda town: len(town.industry.alive), "count", True))),
    Mission("transformed", (Goal("waste", 95, cleared_part, "percent"), Goal("healthy", 85, lambda town: town.soil.healthy, "percent"), Goal("steady", 5, lambda town: town.industry.steady, "days", True),
                            Goal("tidy_works", 3, done("taken_down")))))
