"""The mountain of waste as it is told: its opening scene, what each mission has changed, the end, the moments of the journal, and where each goal begins."""
import math

from .film import Shot, near
from .journal import Moment, animal, at, camp_view, grove, lake_view, place_of
from .land import here
from .missions import built, gained
from .waste_places import secured

TOP = 276., 224.             # middle of the mountain, as in land_landfill.py


def mountain(away=110., yaw=70., pitch=12.):
    return *TOP, away, yaw, pitch


def source(number, away=24., yaw=20., pitch=20.):
    """One of the black waters."""
    return *here.DITCHES[number][0], away, yaw, pitch


def brook(number, away=26., pitch=14.):
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading), pitch


def moments():
    def records(name):
        return lambda world: world.settlement.records[name] > 0
    return (Moment("arrival", lambda world: True, at(*camp_view())),
            Moment("mountain", lambda world: True, at(*mountain())),
            Moment("dry_hollow", lambda world: True, at(*lake_view())),
            Moment("black_water", lambda world: bool(world.settlement.ditches.found), lambda town: source(min(town.ditches.found, default=0))),
            Moment("sorting_hall", records("sorting_hall"), place_of("recycler", 22., 16.)),
            Moment("hauler", records("hauler"), lambda town: (town.machines.hauler.x, town.machines.hauler.z, 16., 40., 16.)),
            Moment("vault", lambda world: built("vault")(world.settlement) > 0, place_of("vault", 16., 18.)),
            Moment("harvest", records("harvested"), place_of("garden", 18., 24.)),
            Moment("compost", records("compost"), place_of("composter", 14., 20.)),
            Moment("newcomers", lambda world: len(world.settlement.agents) > len(here.BEDS), at(*here.FIRE, 20., 30., 17.)),
            Moment("road", lambda world: world.settlement.road.open, at(*here.ROAD_WAY[3], 60., 80., 24.)),
            Moment("exchange", records("exchanges"), place_of("market")),
            Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
            Moment("held_water", lambda world: world.settlement.ditches.held == len(here.DITCHES), at(*lake_view())),
            Moment("half", lambda world: world.settlement.mountain.gone >= 50, at(*mountain())),
            Moment("brook", lambda world: world.settlement.terrain.flowing, lambda town: brook(8)),
            Moment("secured", lambda world: secured(world.settlement) >= 80, place_of("vault", 18., 20.)),
            Moment("flat", lambda world: world.settlement.mountain.left <= 0, at(*mountain(90., 70., 20.))),
            Moment("meadow", lambda world: gained(world.settlement)[0] >= 500, grove),
            Moment("butterflies", animal("insects"), grove), Moment("birds", animal("birds"), grove), Moment("rabbits", animal("rabbits"), grove),
            Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
            Moment("fish", animal("fish"), at(*here.POND, 26., 40., 24.)), Moment("deer", animal("deer"), grove),
            Moment("contract", records("contracts"), place_of("market")),
            Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
            Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*mountain(130., 60., 20.))))


def arrival():
    """Where everything went, then the five who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(7, mountain(), mountain(), "story4_away", card=True),
            Shot(11, mountain(150., 50., 9.), mountain(100., 84., 7.), "story4_mountain", 18.4),
            Shot(10, (240., 236., 20., 70., 6.), (244., 232., 15., 100., 9.), "story4_things", 17.2),
            Shot(10, source(0, 26., 10., 16.), source(0, 15., 50., 20.), "story4_water", 17.8),
            Shot(9, brook(12, 34., 12.), brook(6, 26., 12.), "story4_brook", 7.2),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story4_arrival", 7., truck=(0., 1.)),
            Shot(10, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story4_tools", 7.4, truck=(1., 1.)),
            Shot(10, (*here.FIRE, 26, 70, 12), (*here.LOOK, 260, 45, 32), "story4_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    first = {"survey": mountain(), "flows": place_of("vault", 18., 18.)(town), "capacity": mountain(80., 80., 14.), "intercept": source(0, 34., 20., 22.), "every_matter": place_of("composter", 14., 20.)(town),
             "lower": mountain(), "leftovers": place_of("vault", 16., 16.)(town), "new_relief": mountain(100., 70., 18.), "welcome": place_of("lookout", 20., 12.)(town), "loop": mountain(130., 60., 20.)}[name]
    second = {"survey": source(1), "intercept": lake_view(), "welcome": grove(town), "loop": brook(8), "flows": place_of("recycler", 22., 16.)(town)}.get(name, near(first, 70., 1.3))
    return first, second


def finale(town, photos, entries):
    """The mountain as it was against the ground there is today, then the brook, the birds and the people."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("mountain", "black_water", "dry_hollow", "half") if name in photos and name in views]
    wood = grove(town)
    return [Shot(8, mountain(150., 50., 10.), mountain(100., 84., 9.), "film4_finale", 9.), *(Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs),
            Shot(7, (*here.POND, 46, 60, 18), (*here.POND, 36, 110, 15), "film4_water", 10., mud=.9), Shot(7, brook(4, 24., 12.), brook(13, 26., 14.), "film4_brook", 10.5),
            Shot(6, wood, near(wood, 30., .7), "film4_birds", 11.), Shot(8, (*here.FIRE, 16, 20, 11), (*here.FIRE, 30, 80, 14), "film4_people", 18.7), Shot(9, mountain(120., 40., 16.), mountain(240., 28., 24.), "film_end", 19.3)]


def show(game, name):
    """Bring the player where a goal of this land begins, with what it takes in the hand. False for a goal which every land has."""
    from .town_panel import DITCHES, LAKE, MOUNTAIN
    town = game.world.settlement
    ruins = {ruin.kind: number for number, ruin in reversed(list(enumerate(here.RUINS)))}

    def building(kind, where=here.HOME):
        place = next((place for place in town.yard.places if place.kind == kind), None)
        if place:
            game.look_at(place.x, place.z)
            game.chosen = "place", town.yard.places.index(place)
        else:
            game.look_at(*where)
            game.placing = kind

    def ruin(kind):
        place = here.RUINS[ruins[kind]]
        game.look_at(*(here.ANNEXES[kind][:2] if kind in here.ANNEXES else (place.x, place.z)))
        game.chosen = "ruin", ruins[kind]
    if name in ("sides", "half_gone", "mountain_gone", "covered", "pollution_gone"):
        game.look_at(*town.mountain.spot(3))
        game.placing = MOUNTAIN
    elif name == "black_water":
        number = next((n for n in range(len(here.DITCHES)) if n not in town.ditches.found), 0)
        game.look_at(*here.DITCHES[number][0])
    elif name in ("ditches", "no_leak"):
        number = next((n for n in range(len(here.DITCHES)) if not town.ditches.holds(n)), 0)
        game.look_at(*here.DITCHES[number][1])
        game.placing = DITCHES
    elif name == "outflow":
        game.look_at(*here.OUTLET[min(len(town.lake.firm), len(here.OUTLET) - 1)][:2])
        game.placing = LAKE
    elif name in ("camp_clean", "around_gone"):
        waste = min((item for item in town.items[:town.scattered] if item.loose and not item.marked), key=lambda item: town.paths.far((item.x, item.z)), default=None)
        game.look_at(*((waste.x, waste.z) if waste else here.HOME))
        game.collecting = bool(waste)
    elif name in ("sorted_flows", "sorted_all"):
        ruin("sorting_hall")
    elif name in ("vault", "secured"):
        building("vault", (205., 232.))
    elif name in ("hauler", "hauled", "hauled_more"):
        lorry = town.machines.hauler
        game.look_at(lorry.x, lorry.z)
        game.chosen = ("machine", town.machines.engines.index(lorry)) if lorry.works else ("ruin", lorry.number)
    elif name in ("buffers", "stocks_apart"):
        building("storage", (210., 232.))
    elif name in ("composter", "compost"):
        building("composter")
    elif name == "earth_moved":
        loader = town.machines
        game.look_at(loader.x, loader.z)
        game.chosen = ("machine", 0) if loader.works else ("ruin", loader.number)
    elif name in ("meadow_landfill", "wet_ground", "insects_birds"):
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(here.POND[0] - 18, here.POND[1] + 20)
    elif name == "lookout":
        building("lookout", (here.POND[0] - 14, here.POND[1] - 30))
    elif name in ("steady", "tidy_works"):
        building("storage")
    else:
        return False
    return True
