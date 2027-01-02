"""A game as numbers, texts, lists and dictionaries, and back. Nothing of the picture is kept: it is made again."""
from collections import Counter
import math

from . import basins, chores
from .agents import TOOLS
from .cereals import Field
from .clock import SPEEDS
from .debris import LOOKS, Item
from .garden import Garden
from .herds import Pen
from .improvements import Works
from .land import LANDS, enter, here
from .market import GOODS, Market
from .mill import Mill
from .model import World
from .navigation import Route
from .nursery import Nursery
from .places import PLANS
from .planting import Spot
from .rainwater import Tower
from .removal import Removal
from .washer import Washer
from .waste_places import Composter
from .workshop import RECIPES, Workshop, new_place

FORMAT = 1                  # grows when an older game cannot be read as it is any more
CLOCK = "tick", "pending_ticks", "speed", "paused"
CAMERA = "x", "y", "z", "yaw", "pitch", "distance", "wanted"
ITEM = "kind", "look", "x", "z", "turn", "kg", "marked", "gone", "ruin"
AGENT = "x", "z", "heading", "state", "along", "before", "goal", "tool", "ready", "done", "load"
PLANT = "kind", "look", "x", "z", "full", "turn", "age", "wet", "dry"
STATES = "rest", "home", "fetch", "walk", "work", "deliver", "stuck"


def values(thing, names):
    return {name: getattr(thing, name) for name in names}


def pack(world, camera):
    """What to write. The people hold the reservations: the room kept in the places and the owners of the tools follow."""
    town, terrain = world.settlement, world.terrain
    places = town.yard.places
    agents = [{**values(agent, AGENT), "barrow": agent.barrow, "thirst": agent.thirst, "hunger": agent.hunger, "load": dict(agent.load), "item": agent.item.id if isinstance(agent.item, Item) else None,
               "chore": chores.pack(agent.item, town) if isinstance(agent.item, chores.Chore) else None,
               "stock": places.index(agent.stock) if agent.stock else None,
               "spot": town.spots.index(agent.item) if agent.item in town.spots else None,
               "route": [agent.route.points, agent.route.short] if agent.route else None} for agent in town.agents]
    return {"format": FORMAT, "scene": world.scene.id, "seed": world.scene.seed, "clock": values(world.clock, CLOCK),
            "camera": values(camera, CAMERA), "relief": [[*corner, terrain.corner(*corner)] for corner in sorted(terrain.moved)],
            "depot": dict(town.depot.held), "places": [pack_place(place, places) for place in places[1:]],
            "items": [[getattr(item, name) for name in ITEM] for item in town.items], "agents": agents,
            "plants": [[getattr(plant, name) for name in PLANT] for plant in town.plants if plant.kind != "rock"], "seeds": dict(town.nature.seeds),
            "basins": [basins.pack(basin) for basin in terrain.basins], "pipes": town.pipes.pack(), "drinking": town.drinking.pack(), "meals": town.meals.portions, "fed": [town.meals.foreign, town.meals.fed], "barrels": town.watering.barrels.volume,
            "water": terrain.water if math.isfinite(terrain.water) else None, "spots": [[spot.kind, *spot.place] for spot in town.spots],
            "records": dict(town.records), "brought": town.pipes.brought, "missions": world.missions.pack(), "welcome": town.arrivals.welcome, "knowledge": sorted(town.learned.known),
            "road": town.road.pack(), "soil": town.soil.pack(), "lake": town.lake.pack(), "trade": town.trade.pack(), "animals": town.animals.pack(),
            "help": town.relief.pack(), "priorities": list(town.priorities.order), "opening": world.opening.step, "journal": world.journal.pack(), "machines": town.machines.pack(), "papers": town.papers.pack(), "hoist": town.hoist.pack(), "weather": town.weather.pack(), "grass": town.grass.pack(), "forest": town.forest.pack(), "contracts": town.contracts.pack(), "reserve": town.reserve.pack(), "slopes": town.slopes.pack(), "habitat": town.habitat.pack(), "mountain": town.mountain.pack(), "ditches": town.ditches.pack(), "river": town.river.pack(), "stands": town.stands.pack(), "cereals": town.cereals.pack(), "zones": town.zones.pack(), "trail": town.trail.pack(), "belts": town.belts.pack(), "industry": town.industry.pack(), "energy": town.energy.stock}


def pack_place(place, places):
    """The values new_place() makes it from, or Works() for an improvement and Removal() for what is taken down."""
    if isinstance(place, (Works, Removal)):
        return [place.kind, places.index(place.target), dict(place.held), place.done]
    kept = [place.kind, place.x, place.z, place.turn, dict(place.held), place.done]
    if isinstance(place, Workshop):
        return kept + [list(place.orders), dict(place.made)]
    if isinstance(place, Market):
        return kept + [dict(place.sales)]
    if isinstance(place, (Pen, Field, Mill)):
        return kept + [place.state()]
    if isinstance(place, Composter):
        return kept + [place.ripe]
    if isinstance(place, Washer):
        return kept + [place.part]
    if isinstance(place, Nursery):
        return kept + [place.trays]
    if isinstance(place, Garden):
        return kept + [[[bed.age, bed.wet] for bed in place.beds]]
    return kept + [place.tank.volume] if isinstance(place, Tower) else kept


def unpack(saved, camera):
    """The world of a saved game, the camera being put back. A ValueError, and nothing changed, when it cannot be read."""
    before = here.name
    try:
        if saved["scene"] not in LANDS:
            raise ValueError("Unknown land")
        world = World(saved["scene"])
        if (saved["format"], saved["scene"], saved["seed"]) != (FORMAT, world.scene.id, world.scene.seed):
            raise ValueError("Saved by another version of the game")
        restore(world, saved)
        view = {name: float(saved["camera"][name]) for name in CAMERA}
    except ValueError:
        enter(before)
        raise
    except (KeyError, IndexError, TypeError, AttributeError) as error:
        enter(before)
        raise ValueError(f"Damaged game: {error!r}") from error
    vars(camera).update(view)
    return world


def restore(world, saved):
    clock, town, terrain = world.clock, world.settlement, world.terrain
    for name in CLOCK:
        setattr(clock, name, saved["clock"][name])
    if clock.speed not in SPEEDS or clock.tick < 0:
        raise ValueError("Unknown time")
    for i, j, height in saved["relief"]:
        terrain.raise_corner(i, j, height - terrain.corner(i, j))
    terrain.basins += [basins.Basin(terrain, *basin) for basin in saved.get("basins", ())]
    for basin in terrain.basins:
        if basin.stage:
            town.nature.dig(basin)
    town.watering.barrels.volume = saved.get("barrels", town.watering.barrels.volume)
    if saved["relief"]:
        town.paths.update()
    town.minutes = clock.minutes
    whole = [item for item in town.items if item.ruin is not None]
    town.items = [Item(n, **dict(zip(ITEM, item))) for n, item in enumerate(saved["items"])]
    if all(len(item) < len(ITEM) for item in saved["items"]):       # from before the ruins could be taken apart
        for item in whole:
            item.id = len(town.items)
            town.items.append(item)
    if any(item.kind not in LOOKS or not 0 <= item.look < LOOKS[item.kind] or item.ruin not in (None, *range(len(here.RUINS))) for item in town.items):
        raise ValueError("Unknown waste")
    if "plants" in saved:       # games from before the desert begin theirs with all the seeds
        town.nature.restore(saved["plants"], saved["seeds"], saved["water"])
        town.spots = [Spot(kind, x, z) for kind, x, z in saved["spots"]]
        if any(spot.kind not in town.nature.seeds or not terrain.cell(*spot.place) for spot in town.spots):
            raise ValueError("Unknown seed")
    for name, part in (("road", town.road), ("soil", town.soil), ("lake", town.lake), ("trade", town.trade), ("animals", town.animals), ("help", town.relief), ("priorities", town.priorities), ("papers", town.papers), ("machines", town.machines), ("hoist", town.hoist), ("weather", town.weather), ("grass", town.grass), ("forest", town.forest), ("contracts", town.contracts), ("reserve", town.reserve), ("slopes", town.slopes), ("habitat", town.habitat), ("mountain", town.mountain), ("ditches", town.ditches), ("river", town.river), ("stands", town.stands), ("cereals", town.cereals), ("zones", town.zones), ("trail", town.trail)):
        if name in saved:           # games from before them begin with what is new
            part.restore(saved[name])
    if "grass" not in saved and "herds" in saved:       # only what was mown was kept at first
        town.grass.restore([saved["herds"], 0., False])
    town.energy.stock = float(saved.get("energy", town.energy.stock))
    if "lake" not in saved:
        town.lake.grow_old()
    places = town.yard.places
    del places[1:]              # what stood at first is among the saved ones, if it still does
    for kind, *kept in saved.get("places", ()):
        places.append((Works if kind == "works" else Removal)(places[kept[0]], *kept[1:]) if kind in ("works", "removal") else new_place(kind, *kept))
    if any(place.kind not in (*PLANS, "works", "removal") or isinstance(place, Workshop) and {*place.orders, *place.made} - RECIPES.keys() for place in places[1:]):
        raise ValueError("Unknown place")
    if any(isinstance(place, Market) and not place.sales.keys() <= GOODS.keys() for place in places[1:]):
        raise ValueError("Unknown goods")
    if town.count_ruins() or here.ZONES or saved.get("water") is not None or places[1:] or terrain.basins or town.machines.gone:
        town.open_ground()
    town.pipes.restore(saved.get("pipes", ()))
    for name, part in (("belts", town.belts), ("industry", town.industry)):
        if name in saved:
            part.restore(saved[name])
    if "drinking" in saved:
        town.drinking.restore(saved["drinking"])
    town.meals.portions = float(saved.get("meals", town.meals.portions))
    town.meals.foreign, town.meals.fed = saved.get("fed", (0., 0.))
    town.depot.held = dict(saved["depot"])
    town.arrivals.restore(len(saved["agents"]), saved.get("welcome", True))
    for agent, kept in zip(town.agents, saved["agents"], strict=True):
        for name in AGENT:
            setattr(agent, name, kept[name])
        agent.barrow, agent.thirst, agent.hunger = kept.get("barrow", False), kept.get("thirst", 0.), kept.get("hunger", 0)
        agent.goal = agent.goal and tuple(agent.goal)
        if agent.state not in STATES or agent.tool and agent.tool not in TOOLS:
            raise ValueError("Unknown work")
        if kept["route"]:
            points, short = kept["route"]
            agent.route = Route([tuple(point) for point in points])
            agent.route.short = short
        if agent.tool:
            town.tools[agent.tool] = agent.id
        number = kept.get("stock")
        if number is None and (agent.load or kept["item"] is not None and town.items[kept["item"]].loose):
            number = 0          # from before there was more than the depot
        agent.stock = None if number is None else places[number]
        for kind, kg in agent.load.items():
            agent.stock.expect(kind, kg)
        if kept["item"] is not None:
            agent.item = town.items[kept["item"]]
            agent.item.agent = agent.id
            if agent.item.loose:
                agent.stock.expect(agent.item.kind, agent.item.kg)
        elif kept.get("spot") is not None:
            agent.item = town.spots[kept["spot"]]
            agent.item.agent = agent.id
        elif kept.get("chore"):
            agent.item = chores.unpack(kept["chore"], town)
            agent.item.agent = agent.id
            agent.item.begin()
    # a game from before the missions counts at least what is still there
    town.records.update(saved["records"] if "records" in saved else sum((Counter(shop.made) for shop in town.yard.workshops), Counter(board=sum(place.held.get("board", 0) for place in places))))
    town.pipes.brought = saved.get("brought", 0.)
    town.learned.restore(saved.get("knowledge"))
    world.missions.restore(saved.get("missions"))
    if "opening" in saved:
        world.opening.step = int(saved["opening"])
    else:
        world.opening.leave()
    if "journal" in saved:
        world.journal.restore(saved["journal"])
    else:
        world.journal.begin_late(world)
    town.free_waste()
    town.reason = town.why()
