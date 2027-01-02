"""The scarred land as it is told: its opening scene, what each mission has changed, the end, the moments of the journal, and where each goal begins."""
import math

from .film import Shot, near
from .journal import Moment, animal, at, camp_view, grove, lake_view, place_of
from .land import here
from .missions import built, gained


def zone(number, away=46., yaw=30., pitch=16.):
    return *here.ZONES[number][:2], away, yaw, pitch


def stone(away=17., yaw=14., pitch=7.):
    """The stone of the place of memory."""
    return 282., 158., away, yaw, pitch


def village(away=62., yaw=24., pitch=15.):
    return 258., 216., away, yaw, pitch


def plain(away=190., yaw=40., pitch=22.):
    return 256., 246., away, yaw, pitch


def ditch(number, away=26., pitch=14.):
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading), pitch


def moments():
    def records(name):
        return lambda world: world.settlement.records[name] > 0
    return (Moment("arrival", lambda world: True, at(*camp_view())),
            Moment("plain", lambda world: True, at(*plain())),
            Moment("village_ruin", lambda world: True, at(*village())),
            Moment("dry_hollow", lambda world: True, at(*lake_view())),
            Moment("zones_drawn", lambda world: world.settlement.zones.known == len(here.ZONES), at(*zone(1, 60.))),
            Moment("first_opening", lambda world: world.settlement.zones.opened > 0, at(*zone(0))),
            Moment("harvest", records("harvested"), place_of("garden", 18., 24.)),
            Moment("newcomers", lambda world: len(world.settlement.agents) > len(here.BEDS), at(*here.FIRE, 20., 30., 17.)),
            Moment("forge", records("forge"), at(*here.ANNEXES["forge"][:2], 24., 200., 14.)),
            Moment("old_barn", records("old_barn"), at(*here.ANNEXES["old_barn"][:2], 24., 200., 14.)),
            Moment("school", records("school"), at(*here.ANNEXES["school"][:2], 26., 20., 14.)),
            Moment("road", lambda world: world.settlement.road.open, at(*here.ROAD_WAY[3], 60., 80., 24.)),
            Moment("exchange", records("exchanges"), place_of("market")),
            Moment("washed", records("washed"), place_of("washer", 16., 16.)),
            Moment("remembered", lambda world: world.settlement.zones.remembered, at(*stone(26., 20., 11.))),
            Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
            Moment("stream", lambda world: world.settlement.terrain.flowing, lambda town: ditch(8)),
            Moment("healthy_soil", lambda world: world.settlement.soil.healthy >= 85, at(*here.SOILED, 50., 30., 26.)),
            Moment("meadow", lambda world: gained(world.settlement)[0] >= 500, grove),
            Moment("butterflies", animal("insects"), grove), Moment("birds", animal("birds"), grove), Moment("rabbits", animal("rabbits"), grove),
            Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
            Moment("fish", animal("fish"), at(*here.POND, 26., 40., 24.)), Moment("deer", animal("deer"), grove),
            Moment("contract", records("contracts"), place_of("market")),
            Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
            Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*plain(210., 30., 24.))))


def arrival():
    """What the grass has covered and what it has not, then the five who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(7, plain(), plain(), "story6_quiet", card=True),
            Shot(11, plain(220., 30., 12.), plain(160., 60., 10.), "story6_plain", 18.2),
            Shot(10, village(54., 10., 12.), village(36., 40., 9.), "story6_village", 17.4),
            Shot(9, zone(3, 60., 60., 14.), zone(3, 46., 84., 12.), "story6_zones", 7.),
            Shot(11, stone(24., 40., 9.), stone(11., 8., 6.), "story6_stone", 6.6),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story6_arrival", 7.2, truck=(0., 1.)),
            Shot(10, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story6_tools", 7.5, truck=(1., 1.)),
            Shot(10, (*here.FIRE, 26, 70, 12), (*here.LOOK, 240, 40, 32), "story6_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    first = {"understand": zone(1, 60.), "access": zone(0, 50., 70., 15.), "farms": (*here.ANNEXES["forge"][:2], 26., 200., 13.), "hurt_soil": (*here.SOILED, 48., 30., 24.), "wounds": (*here.CRATERS[1][:2], 34., 40., 20.),
             "water_again": lake_view(), "open_meadows": grove(town), "village": (*here.ANNEXES["school"][:2], 30., 20., 13.), "memory": stone(30., 30., 12.), "given_back": plain(200., 30., 20.)}[name]
    second = {"farms": (*here.ANNEXES["old_barn"][:2], 24., 200., 12.), "hurt_soil": place_of("washer", 16., 15.)(town), "wounds": stone(26., 20., 10.), "water_again": ditch(8), "village": camp_view(), "memory": place_of("lookout", 20., 12.)(town),
              "given_back": stone(20., 10., 8.)}.get(name, near(first, 70., 1.3))
    return first, second


def finale(town, photos, entries):
    """The traces and the path of memory, then the meadows, the water, the horses and the people."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("plain", "village_ruin", "dry_hollow") if name in photos and name in views]
    wood = grove(town)
    return [Shot(10, stone(30., 40., 10.), stone(13., 10., 6.), "film6_finale", 9.), *(Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs),
            Shot(8, (*here.TRAIL_WAY[2], 24., 200., 10.), (*here.TRAIL_WAY[4], 20., 240., 9.), "film6_trail", 9.4), Shot(8, wood, near(wood, 34., .7), "film6_meadow", 10.5),
            Shot(7, (*here.POND, 46, 60, 18), (*here.POND, 36, 110, 15), "film6_water", 17.2, mud=.9), Shot(8, village(60., 14., 14.), village(44., 40., 11.), "film6_village", 18.2),
            Shot(8, (*here.FIRE, 16, 20, 11), (*here.FIRE, 30, 80, 14), "film6_people", 18.8), Shot(9, plain(160., 30., 14.), plain(260., 16., 24.), "film_end", 19.3)]


def show(game, name):
    """Bring the player where a goal of this land begins, with what it takes in the hand. False for a goal which every land has."""
    from .town_panel import LAKE, ROAD, SLOPES, SOIL, TRAIL, ZONES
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
        game.look_at(*here.ANNEXES[kind][:2])
        game.chosen = "ruin", ruins[kind]
    if name in ("zones_known", "corridors", "zones_settled"):
        order = here.CORRIDORS if name == "corridors" else range(len(here.ZONES))
        number = next((n for n in order if (town.zones.states[n] == "unknown" if name == "zones_known" else town.zones.states[n] not in ("open", "kept"))), 0)
        game.look_at(*here.ZONES[number][:2])
        if town.zones.states[number] == "unknown":
            game.placing = ZONES
        else:
            game.chosen = "zone", number
    elif name == "memory_kept":
        game.look_at(*here.ZONES[here.MEMORIAL][:2])
        game.chosen = "zone", here.MEMORIAL
    elif name in ("first_path", "village_way"):
        game.look_at(*here.ROAD_PIECES[next((n for n in range(len(here.ROAD_PIECES)) if n not in town.road.cleared), 0)][:2])
        game.placing = ROAD
    elif name == "inspected":
        ruin(next((kind for kind in here.ANNEXES if ruins[kind] not in town.machines.searched), "school"))
    elif name in here.ANNEXES:
        ruin(name)
    elif name == "beds":
        ruin("school")
    elif name == "salvaged":
        number = next((n for n, kg in enumerate(town.holding) if kg and here.RUINS[n].kind in ("truck", "wreck", "drums", "wagon")), ruins["truck"])
        game.look_at(here.RUINS[number].x, here.RUINS[number].z)
        game.chosen = "ruin", number
    elif name in ("mapped", "removed", "ground_healthy"):
        game.look_at(*here.SOILED)
        game.placing = SOIL
    elif name == "washed":
        building("washer", here.SOILED)
    elif name == "slopes_held":
        game.look_at(*here.SLOPES[0][:2])
        game.placing = SLOPES
    elif name == "filled":
        loader = town.machines
        game.look_at(loader.x, loader.z)
        game.chosen = ("machine", 0) if loader.works else ("ruin", loader.number)
    elif name == "outflow":
        game.look_at(*here.OUTLET[min(len(town.lake.firm), len(here.OUTLET) - 1)][:2])
        game.placing = LAKE
    elif name == "water_out":
        game.look_at(*here.POND)
        game.placing = LAKE if not town.lake.linked else "filter_bed"
    elif name in ("meadow_back", "flowers", "ways", "species"):
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(here.POND[0] - 20, here.POND[1] + 24)
    elif name == "trail_laid":
        game.look_at(*here.TRAIL_WAY[1])
        game.placing = TRAIL
    elif name == "lookout":
        building("lookout", (here.TRAIL_WAY[2][0], here.TRAIL_WAY[2][1] + 10))
    elif name == "around_gone":
        waste = min((item for item in town.items[:town.scattered] if item.loose and not item.marked), key=lambda item: town.paths.far((item.x, item.z)), default=None)
        game.look_at(*((waste.x, waste.z) if waste else here.HOME))
        game.collecting = bool(waste)
    elif name == "safe_water" and town.yard.workshops:
        game.open(town.yard.workshops[0])
    else:
        return False
    return True
