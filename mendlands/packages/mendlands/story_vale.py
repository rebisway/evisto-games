"""The valley of seeds as it is told: its opening scene, what each mission has changed, the end, the moments of the journal, and where each goal begins."""
import math

from .film import Shot, near
from .journal import Moment, animal, at, camp_view, grove, lake_view, place_of
from .land import here
from .missions import built, gained


def stream(number, away=26., pitch=14.):
    x, z, heading = here.OUTLET[number]
    return x, z, away, math.degrees(heading), pitch


def valley(away=150., yaw=20., pitch=14.):
    """From the lake to the mill."""
    return 250., 240., away, yaw, pitch


def mill(away=24., yaw=70., pitch=9.):
    """The mill, from the other bank."""
    return *here.ANNEXES["old_mill"][:2], away, yaw, pitch


def stand(number, away=17., yaw=160., pitch=8.):
    """One of the places where cereals grow wild."""
    x, z = here.REFUGES[number]
    return x, z + 10, away, yaw, pitch


def field(town, away=26., pitch=18.):
    """The field whose crop is the highest, else where they can be."""
    best = max(town.cereals.fields, key=lambda place: place.age, default=None)
    return (best.x, best.z, away, 200., pitch) if best else (232., 250., 1.6 * away, 200., pitch)


def moments():
    def records(name):
        return lambda world: world.settlement.records[name] > 0
    return (Moment("arrival", lambda world: True, at(*camp_view())),
            Moment("valley", lambda world: True, at(*valley())),
            Moment("dry_hollow", lambda world: True, at(*lake_view())),
            Moment("mill_ruin", lambda world: True, at(*mill())),
            Moment("wild_ears", lambda world: bool(world.settlement.stands.known), lambda town: stand(min(town.stands.known, default=0))),
            Moment("harvest", records("harvested"), place_of("garden", 18., 24.)),
            Moment("newcomers", lambda world: len(world.settlement.agents) > len(here.BEDS), at(*here.FIRE, 20., 30., 17.)),
            Moment("road", lambda world: world.settlement.road.open, at(*here.ROAD_WAY[3], 60., 80., 24.)),
            Moment("exchange", records("exchanges"), place_of("market")),
            Moment("spring", lambda world: world.settlement.lake.runs, at(here.SPRING[0], here.SPRING[1] + 4, 20., 160., 20.)),
            Moment("stream", lambda world: world.settlement.terrain.flowing, lambda town: stream(18)),
            Moment("seed_bank", lambda world: built("seed_bank")(world.settlement) > 0, place_of("seed_bank", 14., 16.)),
            Moment("first_grain", records("grain"), field),
            Moment("mill_runs", records("flour"), place_of("mill", 20., 10.)),
            Moment("first_bread", records("bread"), place_of("bakery", 13., 14.)),
            Moment("dry_spell", lambda world: world.settlement.river.tested >= 1, lambda town: stream(24)),
            Moment("meadow", lambda world: gained(world.settlement)[0] >= 500, grove),
            Moment("butterflies", animal("insects"), grove), Moment("birds", animal("birds"), grove), Moment("rabbits", animal("rabbits"), grove),
            Moment("clear_lake", lambda world: world.settlement.lake.good >= 3, at(*lake_view())),
            Moment("fish", animal("fish"), at(*here.POND, 26., 40., 24.)), Moment("deer", animal("deer"), grove),
            Moment("contract", records("contracts"), place_of("market")),
            Moment("camp_grown", lambda world: len(world.settlement.agents) >= 9, at(*camp_view())),
            Moment("emancipated", lambda world: world.missions.done == world.missions.count, at(*valley(190., 20., 22.))))


def arrival():
    """What the valley fed, what it forgot, then the five who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(7, valley(), valley(), "story5_fed", card=True),
            Shot(11, valley(210., 20., 9.), valley(150., 34., 8.), "story5_valley", 18.4),
            Shot(9, stream(40, 40., 10.), stream(28, 28., 9.), "story5_stream", 17.6),
            Shot(10, mill(34., 84., 8.), mill(20., 60., 7.), "story5_mill", 17.9),
            Shot(10, stand(0, 24., 190., 9.), stand(0, 12., 150., 6.), "story5_ears", 7.),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story5_arrival", 7.2, truck=(0., 1.)),
            Shot(10, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story5_tools", 7.5, truck=(1., 1.)),
            Shot(10, (*here.FIRE, 26, 70, 12), (*here.LOOK, 240, 30, 32), "story5_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    first = {"follow_water": (*here.GAUGES[1], 20., 60., 14.), "stream_back": stream(10, 30.), "meadow_vale": grove(town), "wild_cereals": stand(0), "to_fields": field(town, 34.), "bread": mill(22.),
             "plenty": camp_view(), "limits": stream(24, 30.), "mosaic": field(town, 60., 26.), "granary": valley(170., 30., 18.)}[name]
    second = {"follow_water": lake_view(), "stream_back": stream(30, 26.), "wild_cereals": place_of("seed_bank", 13., 14.)(town), "bread": place_of("bakery", 13., 13.)(town), "granary": mill(30., 60., 12.)}.get(name, near(first, 70., 1.3))
    return first, second


def finale(town, photos, entries):
    """The dry lake against what it has become, the mill, the oven, the fields and the people, then a tray of seeds."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("valley", "dry_hollow", "mill_ruin") if name in photos and name in views]
    wood = grove(town)
    return [Shot(9, lake_view(), (*here.POND, 40, 100, 14), "film5_finale", 9., mud=.9), *(Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs),
            Shot(8, mill(26., 84., 9.), mill(15., 62., 8.), "film5_mill", 9.6), Shot(7, place_of("bakery", 16., 13.)(town), near(place_of("bakery", 11., 11.)(town), 24.), "film5_oven", 10.),
            Shot(9, field(town, 30., 14.), near(field(town, 18., 10.), 34.), "film5_fields", 17.4), Shot(6, wood, near(wood, 30., .7), "film5_birds", 18.2),
            Shot(8, (*here.FIRE, 16, 20, 11), (*here.FIRE, 30, 80, 14), "film5_people", 18.8), Shot(7, place_of("seed_bank", 12., 12.)(town), near(place_of("seed_bank", 7., 9.)(town), 14.), "film5_seeds", 19.2),
            Shot(9, valley(160., 24., 16.), valley(260., 12., 26.), "film_end", 19.4)]


def show(game, name):
    """Bring the player where a goal of this land begins, with what it takes in the hand. False for a goal which every land has."""
    from .town_panel import LAKE, RIVER, STANDS
    town = game.world.settlement
    camp = here.HOME

    def building(kind, where=camp):
        place = next((place for place in town.yard.places if place.kind == kind), None)
        if place:
            game.look_at(place.x, place.z)
            game.chosen = "place", town.yard.places.index(place)
        else:
            game.look_at(*where)
            game.placing = kind
    if name in ("gauges", "water_limit", "flow_kept", "flow_low", "dry_days"):
        number = next((n for n in range(len(here.GAUGES)) if n not in town.river.known), 1)
        game.look_at(*here.GAUGES[number])
        game.placing = RIVER
    elif name == "stream":
        game.look_at(*here.OUTLET[min(len(town.lake.firm), len(here.OUTLET) - 1)][:2])
        game.placing = LAKE
    elif name in ("stands", "lots_kept", "harvest_limit"):
        number = next((n for n in range(len(here.WILD)) if n not in town.stands.known), 0)
        game.look_at(*town.stands.spot(number))
        game.placing = STANDS
    elif name == "seed_bank":
        building("seed_bank")
    elif name in ("fields", "fields_many"):
        game.look_at(232., 262.)
        game.placing = "field"
    elif name in ("selection", "sown", "grain", "two_crops", "fertile"):
        building("field", (232., 262.))
    elif name in ("mill", "flour"):
        if built("mill")(town):
            building("mill")
        else:
            number = next(n for n, ruin in enumerate(here.RUINS) if ruin.kind == "old_mill")
            game.look_at(here.RUINS[number].x, here.RUINS[number].z)
            game.chosen = "ruin", number
    elif name in ("bread", "food_days"):
        building("bakery")
    elif name == "people":
        building("shelter")
    elif name == "exported":
        building("market")
    elif name in ("meadow_back", "flowers", "wet_ground", "hedges", "species"):
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(here.POND[0], here.POND[1] + 26)
    elif name == "safe_water" and town.yard.workshops:
        game.open(town.yard.workshops[0])
    else:
        return False
    return True
