"""The missions of the valley of seeds."""
from .cereals import AREA
from .land import PIECE
from .missions import Goal, Mission, built, done, gained

MISSIONS = (
    Mission("follow_water", (Goal("gauges", 3, lambda town: len(town.river.known)), Goal("spring", 4, lambda town: len(town.lake.opened)), Goal("safe_water", 1, done("filter")))),
    Mission("stream_back", (Goal("stream", 200, lambda town: PIECE * len(town.lake.firm), "m"), Goal("flow_kept", 3, lambda town: town.river.steady, "days", True))),
    Mission("meadow_vale", (Goal("meadow_back", 3000, lambda town: gained(town)[0], "m2", True), Goal("flowers", 2, lambda town: town.habitat.kinds, "count", True), Goal("wet_ground", 800, lambda town: town.habitat.wet, "m2", True))),
    Mission("wild_cereals", (Goal("stands", 3, lambda town: len(town.stands.known)), Goal("seed_bank", 1, built("seed_bank")), Goal("lots_kept", 2, lambda town: town.cereals.kept))),
    Mission("to_fields", (Goal("fields", 300, lambda town: AREA * len(town.cereals.fields), "m2"), Goal("selection", 2, lambda town: town.cereals.selected), Goal("sown", 300, lambda town: town.cereals.sown, "m2"))),
    Mission("bread", (Goal("grain", 80, done("grain"), "kg"), Goal("mill", 1, built("mill")), Goal("flour", 30, done("flour"), "kg"), Goal("bread", 20, done("bread_eaten"), "kg"))),
    Mission("plenty", (Goal("people", 9, lambda town: len(town.agents)), Goal("food_days", 3, lambda town: town.meals.left, "days", True), Goal("exported", 30, done("exported"), "kg"), Goal("two_crops", 2, lambda town: town.cereals.grown))),
    Mission("limits", (Goal("water_limit", 1, lambda town: int(town.river.limited), "count", True), Goal("harvest_limit", 1, lambda town: int(town.stands.limited), "count", True), Goal("dry_days", 3, lambda town: town.river.tested, "days"))),
    Mission("mosaic", (Goal("fields_many", 600, lambda town: AREA * len(town.cereals.fields), "m2"), Goal("hedges", 600, lambda town: gained(town)[1], "m2", True), Goal("fertile", 5, lambda town: town.cereals.fertile, "days", True))),
    Mission("granary", (Goal("needs", 5, lambda town: town.meals.fed, "days", True), Goal("flow_low", 5, lambda town: town.river.steady, "days", True), Goal("species", 4, lambda town: len(town.animals.present), "count", True), Goal("water_kept", 5, lambda town: town.lake.best, "days", True))))
