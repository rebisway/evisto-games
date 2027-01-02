"""The missions of the burnt forest."""
from .drinking import PARCHED
from .land import PIECE, here
from .missions import Goal, Mission, built, done, gained

WOODY = "birch", "bush", "pine", "spruce", "oak"
MANY = 10               # trees of a kind for it to count


def collected(kind):
    """kg of a kind of waste which were picked up, without the dead trees which were cut."""
    return lambda town: sum(item.kg for item in town.items[:town.scattered] if item.gone and item.kind == kind)


def lots(town):
    """How many kinds of seeds were gathered here."""
    return sum(town.records["seeds_" + kind] > 0 for kind in WOODY)


def kinds(town):
    """How many kinds of trees the camp has enough of, beyond the refuges."""
    counts = dict.fromkeys(WOODY[2:] + WOODY[:1], 0)
    for plant in town.plants:
        if plant.kind in counts and plant.grown > .3 and all((plant.x - x) ** 2 + (plant.z - z) ** 2 > here.ALIVE ** 2 for x, z in here.REFUGES):
            counts[plant.kind] += 1
    return sum(count >= MANY for count in counts.values())


def flowered(town):
    return sum(town.habitat.flowers.values())


def stream(town):
    """m of the stream whose banks are held."""
    return PIECE * len(town.lake.firm)


MISSIONS = (
    Mission("wounded", (Goal("slopes_known", 4, lambda town: town.slopes.studied), Goal("trail", 150, lambda town: town.road.metres, "m"),
                        Goal("refuges", 3, lambda town: len(town.habitat.found)))),
    Mission("sparing", (Goal("fallen_wood", 400, collected("scrap_wood"), "kg"), Goal("rubbish", 150, collected("mixed_waste"), "kg"),
                        Goal("old_wood", 8, lambda town: town.reserve.trees, "count", True), Goal("sorted", 150, done("sorted"), "kg"))),
    Mission("soil_holds", (Goal("slopes_held", 400, lambda town: town.slopes.area, "m2"), Goal("stream", 200, stream, "m"),
                           Goal("mud_less", 3, lambda town: town.slopes.calm, "days", True))),
    Mission("nursery", (Goal("nursery", 1, built("nursery")), Goal("lots", 3, lots), Goal("saplings", 60, done("saplings")))),
    Mission("meadows", (Goal("meadow_back", 2000, lambda town: gained(town)[0], "m2", True), Goal("flowers", 2, lambda town: town.habitat.kinds, "count", True),
                        Goal("seeds", 12, done("seeds")))),
    Mission("living", (Goal("sawmill", 1, done("sawmill")), Goal("planks", 150, done("board"), "kg"), Goal("quota", 1, lambda town: town.forest.quota, "count", True),
                       Goal("lodging", 1, built("shelter")))),
    Mission("first_woods", (Goal("wood_back", 3000, lambda town: gained(town)[1], "m2", True), Goal("tree_kinds", 2, kinds, "count", True))),
    Mission("wild", (Goal("species", 4, lambda town: len(town.animals.present), "count", True), Goal("ways", 2, lambda town: town.habitat.ways, "count", True),
                     Goal("shelter_wood", 300, lambda town: town.reserve.area, "m2", True))),
    Mission("seasons", (Goal("dry_spell", 1, done("dry_spells")), Goal("drink", 1, lambda town: town.records["dry_spells"] > 0 and all(agent.thirst < PARCHED for agent in town.agents)),
                        Goal("bloom", 500, flowered, "m2", True))),
    Mission("balance", (Goal("habitats", 6000, lambda town: sum(gained(town)), "m2", True), Goal("water_kept", 5, lambda town: town.lake.best, "days", True),
                        Goal("wood_balance", 5, lambda town: town.forest.balance, "days", True), Goal("needs", 5, lambda town: town.meals.fed, "days", True))))
