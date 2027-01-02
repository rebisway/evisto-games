"""The rust works as they are told: their opening scene, what each mission has changed, the end, the moments of the journal, and where each goal begins."""
import math

from .film import Shot, near
from .journal import Moment, animal, at, camp_view, grove, lake_view, place_of
from .land import here
from .missions import gained

YARD = 286., 250.           # middle of the yard between the halls
FOUNDRY = 350., 232.


def annex(hall, away=20., pitch=14.):
    """The part of a hall which is used again, seen from the yard, past the cranes."""
    x, z, turn = here.ANNEXES[hall]
    return x, z, away, math.degrees(turn) + (168 if hall == "sorting_hall" else 205), pitch


def canal(number, away=28., pitch=14., back=0.):
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading) + back, pitch


def moments():
    def records(name):
        return lambda world: world.settlement.records[name] > 0
    return (Moment("arrival", lambda world: True, at(*camp_view())),
            Moment("yard", lambda world: True, at(*YARD, 60., 60., 16.)),
            Moment("dry_hollow", lambda world: True, at(*lake_view())),
            Moment("soiled_yard", lambda world: bool(world.settlement.soil.known), at(*here.SOILED, 46., 30., 28.)),
            Moment("machine_hall", records("machine_hall"), at(*annex("machine_hall"))),
            Moment("sorting_hall", records("sorting_hall"), at(*annex("sorting_hall"))),
            Moment("lodging_hall", records("lodging_hall"), at(*annex("lodging_hall"))),
            Moment("power", lambda world: world.settlement.energy.nominal >= 10, place_of("solar", 18., 20.)),
            Moment("belt", lambda world: sum(world.settlement.belts.carried.values()) > 0, place_of("recycler", 24., 18.)),
            Moment("harvest", records("harvested"), place_of("garden", 18., 24.)),
            Moment("newcomers", lambda world: len(world.settlement.agents) > len(here.BEDS), at(*here.FIRE, 20., 30., 17.)),
            Moment("road", lambda world: world.settlement.road.open, at(*here.ROAD_WAY[3], 60., 80., 24.)),
            Moment("exchange", records("exchanges"), place_of("market")),
            Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
            Moment("canal", lambda world: world.settlement.terrain.flowing, lambda town: canal(18)),
            Moment("machine", records("machines"), at(330., 292., 26., 60., 18.)),
            Moment("healthy_soil", lambda world: world.settlement.soil.done, at(*here.SOILED, 48., 20., 30.)),
            Moment("meadow", lambda world: gained(world.settlement)[0] >= 500, grove),
            Moment("butterflies", animal("insects"), grove), Moment("birds", animal("birds"), grove), Moment("rabbits", animal("rabbits"), grove),
            Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
            Moment("fish", animal("fish"), at(*here.POND, 26., 40., 24.)), Moment("deer", animal("deer"), grove),
            Moment("contract", records("contracts"), place_of("market")),
            Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
            Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*YARD, 90., 60., 20.)))


def arrival():
    """What the plant was, what is left of it, then the five who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(6, (*YARD, 150, 60, 20), (*YARD, 150, 60, 20), "story3_steel", card=True),
            Shot(11, (*YARD, 190, 40, 18), (300, 240, 130, 74, 13), "story3_halls", 18.6),
            Shot(10, (*FOUNDRY, 62, 300, 5), (*FOUNDRY, 46, 336, 7), "story3_furnace", 18.9),
            Shot(10, (286, 256, 34, 82, 9), (276, 256, 26, 112, 7), "story3_silence", 17.2),
            Shot(10, (*here.SOILED, 44, 20, 20), (*here.SOILED, 30, 58, 24), "story3_oil", 16.8),
            Shot(9, canal(20, 34., 12.), canal(8, 26., 12.), "story3_canal", 7.2),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story3_arrival", 7., truck=(0., 1.)),
            Shot(10, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story3_tools", 7.4, truck=(1., 1.)),
            Shot(10, (*here.FIRE, 26, 70, 12), (*here.LOOK, 250, 35, 34), "story3_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    first = {"diagnosis": (*YARD, 120., 50., 20.), "second_life": annex("machine_hall"), "power": place_of("battery", 14., 18.)(town), "sorting_line": annex("sorting_hall"), "belts": place_of("recycler", 26., 18.)(town),
             "making": place_of("market")(town), "basins": lake_view(), "ground_back": (*here.SOILED, 46., 25., 26.), "lodgings": annex("lodging_hall"), "transformed": (*YARD, 130., 40., 18.)}[name]
    second = {"diagnosis": (*FOUNDRY, 50., 320., 9.), "power": place_of("solar", 16., 18.)(town), "basins": canal(12), "lodgings": grove(town), "transformed": camp_view()}.get(name, near(first, 70., 1.3))
    return first, second


def finale(town, photos, entries):
    """The dead yard against what has become of it, the belts, the canal, the gardens and the people."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("arrival", "yard", "dry_hollow", "soiled_yard") if name in photos and name in views]
    wood = grove(town)
    return [Shot(7, (*YARD, 190, 40, 18), (300, 240, 130, 74, 13), "film3_finale", 9.), *(Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs),
            Shot(8, (286, 256, 34, 82, 9), annex("sorting_hall", 22.), "film3_belts", 10.5), Shot(7, canal(4, 30., 12.), canal(18, 30., 14.), "film3_canal", 10., mud=.8),
            Shot(6, wood, near(wood, 30., .7), "film3_wood", 11.), Shot(8, annex("lodging_hall", 26.), annex("lodging_hall", 15., 11.), "film3_people", 18.7),
            Shot(9, (*YARD, 120, 40, 16), (*YARD, 250, 28, 24), "film_end", 19.3)]


def show(game, name):
    """Bring the player where a goal of this land begins, with what it takes in the hand. False for a goal which every land has."""
    from .town_panel import BELT, LAKE, ROAD, SOIL
    town = game.world.settlement
    ruins = {ruin.kind: number for number, ruin in reversed(list(enumerate(here.RUINS)))}

    def ruin(kind):
        place = here.RUINS[ruins[kind]]
        game.look_at(*(here.ANNEXES[kind][:2] if kind in here.ANNEXES else (place.x, place.z)))
        game.chosen = "ruin", ruins[kind]

    def building(kind, where=here.HOME):
        place = next((place for place in town.yard.places if place.kind == kind), None)
        if place:
            game.look_at(place.x, place.z)
            game.chosen = "place", town.yard.places.index(place)
        else:
            game.look_at(*where)
            game.placing = kind
    if name == "inspected":
        ruin(next((here.RUINS[number].kind for number in here.SEARCHED if number not in town.machines.searched and number not in town.machines.wanted), "office"))
    elif name in ("machine_hall", "sorting_hall", "lodging_hall"):
        ruin(name)
    elif name in ("four_kits", "eight_kits", "new_materials") and town.yard.workshops:
        shop = next((shop for shop in town.yard.workshops if shop.kind == "mechanic"), town.yard.workshops[0])
        game.look_at(shop.x, shop.z)
        game.open(shop)
    elif name == "repaired":
        ruin("old_panels")
    elif name in ("nominal", "energy_used"):
        building("solar") if town.machines.panels.works else ruin("old_panels")
    elif name == "battery":
        building("battery")
    elif name in ("mapped", "earth_treated", "ground_healthy"):
        game.look_at(*here.SOILED)
        game.placing = SOIL
    elif name == "service_road":
        game.look_at(*here.ROAD_PIECES[next((n for n in range(len(here.ROAD_PIECES)) if n not in town.road.cleared), 0)][:2])
        game.placing = ROAD
    elif name in ("sorted_line", "belt_metres", "belt_kinds", "belt_carried"):
        game.look_at(*here.ANNEXES["sorting_hall"][:2])
        if name != "sorted_line":
            game.placing = BELT
    elif name == "stocks_apart":
        building("storage", here.ANNEXES["sorting_hall"][:2])
    elif name == "contract":
        building("market")
    elif name in ("water_treated", "water_out", "mud_away"):
        game.look_at(*here.POND)
        game.placing = LAKE if not town.lake.linked else "filter_bed"
    elif name == "works_nursery":
        building("nursery")
    elif name == "corridor":
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(here.POND[0] - 20, here.POND[1] + 24)
    elif name in ("trades", "steady"):
        game.look_at(*YARD)
    elif name == "tidy_works":
        building("storage")
    else:
        return False
    return True
