"""The burnt forest as it is told: its opening scene, what each mission has changed, the end, the moments of the journal, and where each goal begins."""
import math

from .film import Shot, near
from .journal import Moment, animal, at, camp_view, grove, lake_view, place_of
from .land import here
from .missions import built, gained

SNAGS = 132., 196.          # where the dead trees are the thickest


def refuge(number, away=34., yaw=40., pitch=16.):
    return *here.REFUGES[number], away, yaw, pitch


def slope(number, away=40., pitch=18.):
    """A steep bank seen from the bottom of the valley."""
    x, z, up = here.SLOPES[number]
    return x, z, away, math.degrees(up), pitch


def stream(number, away=26., pitch=14.):
    """The stream, seen along its way."""
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading), pitch


def planted(town):
    """The plants which the inhabitants have planted or which have come up by themselves."""
    return [plant for plant in town.plants if plant.kind not in ("rock", "bush") and all(math.dist((plant.x, plant.z), place) > here.ALIVE for place in here.REFUGES)]


def first_plant(town):
    found = planted(town)
    return (found[0].x, found[0].z, 14., 35., 16.) if found else (*here.FIRE, 26., 30., 18.)


def new_wood(town):
    found = planted(town)
    if not found:
        return grove(town)
    return sum(plant.x for plant in found) / len(found), sum(plant.z for plant in found) / len(found), 60., 40., 18.


def moments():
    def records(name):
        return lambda world: world.settlement.records[name] > 0
    return (Moment("arrival", lambda world: True, at(*camp_view())),
            Moment("dry_hollow", lambda world: True, at(*lake_view())),
            Moment("slopes", lambda world: True, lambda town: slope(0)),
            Moment("refuge", lambda world: bool(world.settlement.habitat.found), lambda town: refuge(min(town.habitat.found, default=0))),
            Moment("sorting", lambda world: built("sorting")(world.settlement) > 0, place_of("sorting")),
            Moment("craft_shop", lambda world: built("craft_shop")(world.settlement) > 0, place_of("craft_shop")),
            Moment("first_seed", lambda world: bool(planted(world.settlement)), first_plant),
            Moment("harvest", records("harvested"), place_of("garden", 18., 24.)),
            Moment("nursery", records("saplings"), place_of("nursery", 14., 20.)),
            Moment("newcomers", lambda world: len(world.settlement.agents) > len(here.BEDS), at(*here.FIRE, 20., 30., 17.)),
            Moment("road", lambda world: world.settlement.road.open, at(*here.ROAD_WAY[4], 60., 80., 24.)),
            Moment("exchange", records("exchanges"), place_of("market")),
            Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
            Moment("held", lambda world: world.settlement.slopes.area >= 400, lambda town: slope(0)),
            Moment("stream", lambda world: world.settlement.terrain.flowing, lambda town: stream(12)),
            Moment("sawmill", records("sawmill"), at(here.RUINS[0].x, here.RUINS[0].z, 18., 130., 18.)),
            Moment("meadow", lambda world: gained(world.settlement)[0] >= 800, new_wood),
            Moment("butterflies", animal("insects"), first_plant),
            Moment("birds", animal("birds"), new_wood),
            Moment("rabbits", animal("rabbits"), new_wood),
            Moment("dry_spell", records("dry_spells"), new_wood),
            Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
            Moment("fish", animal("fish"), at(here.POND[0], here.POND[1], 26., 40., 24.)),
            Moment("deer", animal("deer"), new_wood),
            Moment("herd", records("tamed"), place_of("pen", 18., 24.)),
            Moment("fox", animal("foxes"), new_wood),
            Moment("contract", records("contracts"), place_of("market")),
            Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
            Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*lake_view())))


def arrival():
    """What the fire has left, then the four who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(6, (220, 250, 300, 20, 24), (220, 250, 300, 20, 24), "story2_fire", card=True),
            Shot(10, (232, 250, 300, 200, 22), (232, 230, 220, 178, 17), "story2_trunks", 18.4),
            Shot(10, (*SNAGS, 26, 40, 7), (SNAGS[0] + 6, SNAGS[1], 34, 86, 10), "story2_silence", 17.4),
            Shot(10, slope(0, 46., 12.), near(slope(0, 46., 12.), 30., .7), "story2_soil", 17.),
            Shot(9, stream(26, 30., 12.), stream(14, 24., 12.), "story2_stream", 7.2),
            Shot(10, refuge(0, 44., 20., 14.), refuge(0, 26., 60., 10.), "story2_refuges", 6.8),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story2_arrival", 7., truck=(0., 1.)),
            Shot(9, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story2_learn", 7.4, truck=(1., 1.)),
            Shot(10, (*here.FIRE, 24, 70, 12), (*here.LOOK, 260, 35, 36), "story2_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    reserve = (*(town.reserve.at or SNAGS), 36., 40., 14.)
    first = {"wounded": slope(1), "sparing": reserve, "soil_holds": slope(0), "nursery": place_of("nursery", 14., 20.)(town), "meadows": new_wood(town),
             "living": (here.RUINS[0].x, here.RUINS[0].z, 18., 130., 18.), "first_woods": new_wood(town), "wild": refuge(0), "seasons": new_wood(town), "balance": camp_view()}[name]
    second = {"wounded": refuge(1), "soil_holds": stream(14), "living": place_of("shelter")(town), "wild": lake_view(), "seasons": lake_view(), "balance": (220., 250., 200., 30., 24.)}.get(name, near(first, 70., 1.3))
    return first, second


def finale(town, photos, entries):
    """The black trunks against what has become of them, then down the stream, over the flowers, to the young wood and the people."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("arrival", "dry_hollow", "slopes", "first_seed") if name in photos and name in views]
    wood = new_wood(town)
    return [Shot(7, (232, 250, 300, 200, 22), (232, 230, 220, 178, 17), "film2_finale", 9.), *(Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs),
            Shot(7, (here.SPRING[0], here.SPRING[1] + 6, 26, 150, 16), (*here.POND, 46, 100, 18), "film2_water", 10., mud=.95), Shot(8, stream(6, 22., 12.), stream(30, 26., 14.), "film2_stream", 10.5),
            Shot(7, wood, near(wood, 40., .5), "film2_wood", 11.), Shot(7, refuge(0, 50., 20., 18.), refuge(0, 30., 70., 12.), "film2_wild", 17.5),
            Shot(8, (*here.FIRE, 16, 20, 11), (*here.FIRE, 30, 80, 14), "film2_people", 18.7), Shot(9, (200, 250, 120, 40, 18), (225, 235, 320, 28, 26), "film_end", 19.3)]


def show(game, name):
    """Bring the player where a goal of this land begins, with what it takes in the hand. False for a goal which every land has."""
    from .town_panel import LAKE, ROAD, ROCK, SLOPES
    town = game.world.settlement
    if name in ("slopes_known", "slopes_held", "mud_less"):
        slopes = town.slopes
        todo = next((number for number in range(len(slopes.spots)) if number not in slopes.known or number < slopes.steep and number not in slopes.held), 0)
        game.look_at(*slopes.spot(todo))
        game.placing = SLOPES
    elif name == "trail":
        game.look_at(*here.ROAD_PIECES[next((n for n in range(len(here.ROAD_PIECES)) if n not in town.road.cleared), 0)][:2])
        game.placing = ROAD
    elif name in ("refuges", "ways"):
        game.look_at(*here.REFUGES[next((n for n in range(len(here.REFUGES)) if n not in town.habitat.found), 0)])
    elif name in ("fallen_wood", "rubbish"):
        kind = "scrap_wood" if name == "fallen_wood" else "mixed_waste"
        waste = min((item for item in town.items[:town.scattered] if item.loose and not item.marked and item.kind == kind), key=lambda item: town.paths.far((item.x, item.z)), default=None)
        if waste:
            game.collecting = True
            game.look_at(waste.x, waste.z)
    elif name in ("old_wood", "shelter_wood"):
        game.look_at(*(town.reserve.at or SNAGS))
        game.placing = ROCK
    elif name == "stream":
        game.look_at(*here.OUTLET[min(len(town.lake.firm), len(here.OUTLET) - 1)][:2])
        game.placing = LAKE
    elif name in ("nursery", "saplings", "lodging"):
        kind = "shelter" if name == "lodging" else "nursery"
        place = next((place for place in town.yard.places if place.kind == kind), None)
        if place:
            game.look_at(place.x, place.z)
            game.chosen = "place", town.yard.places.index(place)
        else:
            game.look_at(*here.HOME)
            game.placing = kind
    elif name in ("lots", "seeds"):
        game.look_at(*here.REFUGES[min(2, town.records["seeds"] // 8)])
        game.planting = "gather"
    elif name in ("quota", "wood_balance"):
        game.look_at(*here.REFUGES[0])
        game.planting = "fell"
    elif name == "sawmill":
        game.look_at(here.RUINS[0].x, here.RUINS[0].z)
        game.chosen = "ruin", 0
    elif name == "planks" and town.yard.workshops:
        game.look_at(town.yard.workshops[0].x, town.yard.workshops[0].z)
        game.open(town.yard.workshops[0])
    elif name in ("meadow_back", "flowers", "bloom", "wood_back", "tree_kinds", "dry_spell", "habitats", "species"):
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(here.POND[0] - 10, here.POND[1] + 26)
    elif name == "drink":
        game.look_at(*here.WATER[:2])
    else:
        return False
    return True
