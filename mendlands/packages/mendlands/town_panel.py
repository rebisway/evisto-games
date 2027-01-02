"""What the header and the footer tell about the depot, the inhabitants and the waste."""
import math

from . import removal
from .agents import TOOLS
from .basins import RADIUS
from .belts import CHOICES, Fit
from .cereals import CHOICES as CROPS_ASKED, DAYS as RIPENS, FALLOW, ROTATION, SPARED, Field, Reap
from .chores import Boil, Build, Craft, Dig, Cook, Drink, Harvest, Haul, Lay, Pump, Refill, Sort, Sow, Till, Water
from .drinking import PARCHED
from .energy import Supply
from .engines import Care, TIRED
from .forest import Fell, Gather, timber
from .garden import DAYS, Garden
from .grass import EATS, HIGH, TILE
from .herds import KINDS as RAISED, RACK, TRUST, TROUGH, Collect, Fill, Mow, Pen
from .groundwork import Spread, Work
from .improvements import IMPROVEMENTS, Works
from .land import here
from .pond import depth, near_pond
from .knowledge import KNOWLEDGE
from .machines import Drive, Repair, Search
from .market import Market
from .meals import HUNGRY
from .mill import CHOICES as MILL_USES, Mill
from .pipes import VALVES
from .nursery import TRAYS, Nursery, Pot
from .places import PLANS
from .planting import Spot
from .pollution import CLEAN, WORST, inside
from .rainwater import CAUGHT, RainSheet, Tower
from .river import TARGET
from .road import near as on_road
from .ruins import TREES
from .salvage import KEPT
from .watering import THIRSTY
from .workshop import Workshop
from .zones import ASKED, KEPT as FENCED, KNOWN, OFFERED, OPEN

BASIN = "basin"             # what is in the hand when a hollow is to be dug
BELT = "belt"               # the same when a conveyor is to be laid
PIPE = "pipe"               # the same when a pipe is to be laid
ROCK = "reserve"            # the same for the rock which is left bare
MOUND = "mound"             # the same for the place where the loader takes the rubble
ROAD, SOIL, SLOPES, DITCHES, RIVER, STANDS, ZONES, TRAIL, LAKE, MOUNTAIN = GROUNDS = "road", "soil", "slopes", "ditches", "river", "stands", "zones", "trail", "lake", "mountain"      # the same to ask for the work on the road, on the soiled terrace, on the steep banks, on the ditches, on the old sluices, in the wild cereals, around the closed zones, on the path of memory, around the lake or on the landfill
# what is built, by families: the picture and the name of each, then its places in the order of the bar
FAMILIES = {"hammer": ("family_works", ("storage", "sorting", "craft_shop", "market", "vault", "washer")), "energy": ("family_energy", ("solar", "battery", "wheel", BELT, "garage")),
            "meals": ("family_life", ("shelter", "garden", "pen", "nursery", "lookout")),
            "bucket": ("family_water", (BASIN, PIPE, "rain_sheet", "water_tower", "filter_bed")), "spade": ("family_grounds", (*GROUNDS, ROCK)), "grain": ("family_crops", ("field", "seed_bank", "mill", "bakery", "composter"))}
FORESTRY = "fell", "gather"  # the same as a seed in the hand, to mark the plants which are felled or give their seeds
EIGHTH = math.tau / 8       # turn of a place in the hand


def kinds_of(family):
    """The places of a family which this land has."""
    absent = () if here.SOILED else (SOIL,), () if here.SLOPES else (SLOPES,), () if here.BROOK else ("wheel", "mill"), (ROCK,) if here.ANNEXES else (), () if here.MOUNTAIN else (MOUNTAIN, DITCHES), () if here.WILD else (RIVER, STANDS, "field", "seed_bank"), () if here.ZONES else (ZONES, TRAIL), () if here.SOILED or here.MOUNTAIN else ("washer",)
    return tuple(kind for kind in FAMILIES[family][1] if kind not in sum(absent, ()))


def doing(tr, town, agent):
    if agent.state == "rest" and town.sleeping:
        return tr("sleep")
    if town.meals.eating(agent):
        return tr("eating")
    if agent.state == "work" and isinstance(agent.item, Spot):
        return tr("planting")
    if isinstance(agent.item, Drive):
        return tr("driving" if agent.state == "work" else "to_drive" if agent.item.engine.name == "loader" else "to_dig_with")
    if agent.state == "work" and isinstance(agent.item, (Search, Repair)):
        return tr("searching" if isinstance(agent.item, Search) else "repairing")
    if isinstance(agent.item, Drink):
        return tr("drinking" if agent.state == "work" else "to_drink")
    if isinstance(agent.item, Fit):
        return tr("fitting" if agent.item.full else "to_spread")
    if isinstance(agent.item, Pot):
        return tr("potting" if agent.item.full else "to_spread")
    if isinstance(agent.item, Spread):
        return tr("spreading" if agent.item.full else "to_spread")
    if agent.state == "work" and isinstance(agent.item, Work):
        return tr("task_" + agent.item.task)
    if isinstance(agent.item, Cook):
        return tr("cooking" if agent.item.full else "to_cook")
    if agent.state == "work" and isinstance(agent.item, Sow):
        return tr("harvesting" if isinstance(agent.item, (Harvest, Reap)) else "sowing")
    if isinstance(agent.item, Boil):
        return tr("boiling" if agent.item.full else "to_boil")
    if agent.state == "work" and isinstance(agent.item, Craft):
        return tr("charring" if agent.item.by_fire else "crafting")
    if isinstance(agent.item, (Lay, Pump)):
        return tr("laying" if isinstance(agent.item, Lay) else "pumping" if agent.state == "work" else "to_pump")
    if isinstance(agent.item, Supply):
        return tr("supplying")
    if agent.state == "work" and isinstance(agent.item, Care):
        return tr("caring")
    if isinstance(agent.item, Fell):
        return tr("felling" if agent.state == "work" and not isinstance(agent.item, Gather) else "gathering" if isinstance(agent.item, Gather) else "to_fell")
    if isinstance(agent.item, Mow):
        return tr("bringing_hay" if agent.item.full else "to_mow")
    if isinstance(agent.item, Fill):
        return tr("filling_trough")
    if isinstance(agent.item, Collect):
        return tr("collecting_food")
    if isinstance(agent.item, Refill):
        return tr("refilling")
    if isinstance(agent.item, Water):
        return tr("watering" if agent.item.full else "to_water")
    if agent.state == "work" and isinstance(agent.item, (Dig, Till)):
        return tr("digging")
    if agent.state == "work" and isinstance(agent.item, (Build, Sort)):
        return tr("building" if isinstance(agent.item, Build) else "sorting_waste")
    if agent.state == "fetch" and isinstance(agent.item, Haul):
        return tr("carrying")
    if agent.state == "deliver" and not agent.load:
        return tr("tool_back")
    if agent.state == "work" and agent.item and not agent.item.loose:
        return tr("dismantle")
    return tr(agent.state)


def draw_town(game, bar, tr):
    """Collecting, planting, building, the workshop, then a portrait for each inhabitant."""
    town = game.world.settlement
    if game.placing:            # their choices take the room of the rest
        draw_build(game, bar, tr)
        return
    if bar.add("collect", tr("collecting" if game.collecting else "collect"), "C", on=game.collecting):
        game.collecting, game.planting, game.placing = not game.collecting, None, None
        game.selected = game.chosen = None
    draw_seeds(game, bar, tr)
    draw_build(game, bar, tr)
    if game.placing or game.planting:       # the same
        return
    draw_windows(game, bar, tr, town)
    if game.chosen and game.chosen[0] == "ruin":
        draw_order(bar, tr, town, game.chosen[1])
        draw_machine_orders(bar, tr, town, game.chosen[1])
        if (engine := repairable(town, game.chosen[1])) and engine.works and engine.name == "sawmill":
            draw_care(bar, tr, town.machines, engine)
    if game.chosen and game.chosen[0] == "pipe" and game.chosen[1] < len(town.pipes.lines):
        draw_pipe(game, bar, tr, town, town.pipes.lines[game.chosen[1]])
    if game.chosen and game.chosen[0] == "belt" and game.chosen[1] < len(town.belts.lines):
        draw_belt(game, bar, tr, town, town.belts.lines[game.chosen[1]])
    if game.chosen and game.chosen[0] == "machine":
        if game.chosen[1] < 2:
            (draw_excavator if game.chosen[1] else draw_loader)(game, bar, tr, town.machines)
        if town.machines.engines[game.chosen[1]] is town.machines.hauler:
            draw_hauler(bar, tr, town.machines.hauler)
        draw_care(bar, tr, town.machines, town.machines.engines[game.chosen[1]])
    if game.chosen and game.chosen[0] == "zone":
        draw_zone(game, bar, tr, town.zones, game.chosen[1])
    if game.chosen and game.chosen[0] == "place" and not town.yard.places[game.chosen[1]].built:
        if bar.add("give_up", tr("give_up"), "X"):
            town.give_up(town.yard.places[game.chosen[1]])
            game.chosen = None
    elif game.chosen and game.chosen[0] == "place":
        place = town.yard.places[game.chosen[1]]
        if isinstance(place, Field):
            draw_field(bar, tr, town, place)
        elif isinstance(place, Mill):
            draw_mill(bar, tr, place)
        draw_herd(bar, tr, town, place)
        draw_improve(bar, tr, town, town.yard.places[game.chosen[1]])
        draw_removal(game, bar, tr, town, town.yard.places[game.chosen[1]])
    bar.gap()
    chosen = town.yard.places[game.chosen[1]] if game.chosen and game.chosen[0] == "place" else None
    choosing = isinstance(chosen, Pen) and chosen.built and not chosen.number      # the kinds of animals take the room of the portraits
    bar.make_room(len(town.agents), 7)
    for agent in () if choosing else town.agents:
        if bar.person(agent.id, agent.name, doing(tr, town, agent), game.chosen == ("agent", agent.id)):
            game.follow(agent)
    if bar.add("priorities", tr("priorities"), "L", on=game.opened is town.priorities):
        game.open_page("priorities")
    missions = game.world.missions
    if bar.add("missions", tr("missions"), "M", on=game.opened is missions, badge=f"{missions.done}/{missions.count}"):
        game.open_page("missions")
    if bar.add("knowledge", tr("knowledge"), "K", on=game.opened is town.learned, badge=f"{len(town.learned.known)}/{len(KNOWLEDGE)}"):
        game.open_page("knowledge")
    if (town.papers.found or town.machines.wanted) and bar.add("papers", tr("papers"), "7", on=game.opened is town.papers, badge=str(town.papers.unread or "")):
        game.open_page("papers")
    if town.trade.market and bar.ui.key("8"):           # else from the market
        game.open_page("contracts")
    journal = game.world.journal
    if bar.add("journal", tr("journal"), "5", on=game.opened is journal, badge=str(len(journal.entries))) and journal.entries:
        game.open_page("journal")


def draw_windows(game, bar, tr, town):
    """The ways to the store and to the workshop, whose windows open beside the scene, see window.py."""
    opened, yard = game.opened, town.yard
    kind = opened and game.windows[opened.kind].title
    if bar.add("store", tr("store"), "I", on=kind == "store"):
        game.open(None if kind == "store" else yard.depot)
    if yard.workshops:
        orders = sum(len(shop.orders) for shop in yard.workshops)
        if bar.add("craft_shop", tr("craft_shop"), "H", on=kind == "craft_shop", badge=str(orders or "")):
            game.open(None if kind == "craft_shop" else yard.workshops[0])
    if town.trade.market and bar.ui.key("y"):           # else from the store, or with a click on it
        game.open(None if kind == "market" else town.trade.market)
    if town.arrivals.shelters and bar.ui.key("j"):      # else with a click on a shelter: the bar has no room left
        game.open(None if kind == "inhabitants" else town.arrivals.shelters[0])


def amounts(tr, kilograms):
    """Kilograms of several kinds, in words, without the unit: a line has little room."""
    return ", ".join(tr("amount", tr(kind), kg) for kind, kg in kilograms.items())


def draw_build(game, bar, tr):
    """Building: a button for each family, then one for each of its places, with what it asks for."""
    if bar.add("build", tr("stop_building" if game.placing else "build"), "O", on=bool(game.placing)):
        kind = None if game.placing else FAMILIES["hammer"][1][0]
        game.clear()
        game.placing = kind
    if game.placing:
        bar.gap()
        family = next((picture for picture, (_, kinds) in FAMILIES.items() if game.placing in kinds), None)
        for picture, (name, _) in FAMILIES.items():
            if bar.add(picture, tr(name), on=picture == family) and picture != family:
                family, game.placing, game.points, game.refused = picture, kinds_of(picture)[0], [], None
        bar.gap()
        kinds = kinds_of(family) if family else ()
        if kinds and bar.ui.key("b"):
            game.placing, game.points, game.refused = kinds[(kinds.index(game.placing) + 1) % len(kinds)], [], None
        for kind in kinds:
            cost = f" ({amounts(tr, PLANS[kind].cost)})" if kind in PLANS else ""
            if bar.add(kind, tr(kind) + cost, on=kind == game.placing):
                game.placing, game.points, game.refused = kind, [], None
        bar.gap()
        if game.placing in GROUNDS:
            ground = getattr(game.world.settlement, game.placing)
            if bar.add("give_up" if ground.ordered else "rake", tr("stop_ground" if ground.ordered else "start_" + game.placing), "X", on=ground.ordered):
                game.world.settlement.work_on(ground, not ground.ordered)
        if game.placing in (RIVER, STANDS):
            draw_limit(bar, tr, getattr(game.world.settlement, game.placing), game.placing)
        if game.placing in PLANS and game.placing not in ("rain_sheet", "mill") and bar.add("turn_place", tr("turn_place"), "X"):
            game.turn = (game.turn + EIGHTH) % math.tau
        bar.gap()


def draw_seeds(game, bar, tr):
    """Planting, and the seed in the hand."""
    seeds = game.world.settlement.nature.seeds
    kinds = list(seeds)
    if bar.add("plant", tr("stop_planting" if game.planting else "plant"), "V", on=bool(game.planting), badge=str(sum(seeds.values()))):
        game.planting = None if game.planting else next((kind for kind in kinds if seeds[kind]), kinds[0])
        game.collecting, game.selected, game.chosen, game.placing, game.refused = False, None, None, None, None
    if game.planting:
        bar.gap()
        for kind in kinds:
            if bar.add(kind, tr(kind), on=kind == game.planting, badge=str(seeds[kind]), dim=not seeds[kind]):
                game.planting = kind
        bar.gap()
        for work, picture in zip(FORESTRY, ("saw", "gather")):
            ordered = len(game.world.settlement.forest.marks[work])
            if bar.add(picture, tr(work), on=work == game.planting, badge=str(ordered or "")):
                game.planting = work
        kinds += FORESTRY
        forest = game.world.settlement.forest
        if bar.add("priorities", tr("quota", forest.allowed, forest.cut) if forest.quota else tr("no_quota"), "X", on=forest.quota):
            forest.quota = not forest.quota
        if bar.ui.key("b"):
            game.planting = kinds[(kinds.index(game.planting) + 1) % len(kinds)]
        bar.gap()


def draw_limit(bar, tr, ground, name):
    """The button which keeps water for what lives downstream, or wild plants for the next year."""
    if bar.add("valve" if name == RIVER else "priorities", tr(("no_limit_" if ground.limited else "limit_") + name, TARGET if name == RIVER else 100 * SPARED), "U", on=ground.limited):
        ground.limited = not ground.limited


def draw_field(bar, tr, town, field):
    """What is sown there, a button for each crop, then the rotation and the rest."""
    pictures = {"einkorn": "grain", "emmer": "stands", "lentils": "lentils", ROTATION: "turn_place", FALLOW: "give_up"}
    for choice in CROPS_ASKED:
        lots = town.cereals.lots.get(choice)
        if bar.add(pictures[choice], tr("sow_" + choice), on=field.choice == choice, badge="" if lots is None else str(lots), dim=lots == 0):
            field.choice = choice


def draw_mill(bar, tr, mill):
    """What its wheel is for."""
    for choice, picture in zip(MILL_USES, ("mill", "flour", "energy")):
        if bar.add(picture, tr("mill_" + choice), on=mill.choice == choice):
            mill.choice = choice


def draw_zone(game, bar, tr, zones, number):
    """Have the team from outside open a zone, or leave it closed behind a fence."""
    refused, state = zones.refusal(number), zones.states[number]
    if number != here.MEMORIAL and state != FENCED:
        price = zones.price()
        label = tr(refused, price) if refused else tr("zone_call", price) if price else tr("zone_call_free", OFFERED - zones.visits)
        if bar.add("zones", label, "U", on=state == ASKED, dim=bool(refused)) and not refused:
            zones.call(number)
    if state in (KNOWN, FENCED) and bar.add("give_up" if state == FENCED else "reserve", tr("zone_free" if state == FENCED else "zone_keep"), "X", on=state == FENCED):
        zones.keep(number, state != FENCED)


def describe_zone(tr, zones, number):
    """What a zone is, and what happens to it."""
    state = zones.states[number]
    text = tr("zone_fenced_state") if state == FENCED and number in zones.fenced else tr("zone_state_" + state)
    return tr("zone_there", number + 1, tr("zone_of_memory") if number == here.MEMORIAL else "", text)


def tools_for(tr, task):
    return ", ".join(tr(name) for name, (_, tasks) in TOOLS.items() if task in tasks)


def draw_order(bar, tr, town, ruin):
    """The button which has a ruin taken apart, or not any more."""
    if not town.whole[ruin]:
        return
    ordered = town.ordered(ruin)
    if bar.add("take_apart", tr("leave_ruin" if ordered else "take_apart"), "X", on=ordered):
        town.take_apart(ruin, not ordered)


def repairable(town, ruin):
    """The machine which a ruin still is, or None."""
    return next((engine for engine in town.machines.engines if engine.number == ruin), None)


def draw_machine_orders(bar, tr, town, ruin):
    """The buttons which have an old building searched, or a machine repaired."""
    machines = town.machines
    if ruin in here.SEARCHED and ruin not in machines.searched:
        wanted = ruin in machines.wanted
        if bar.add("search", tr("no_search" if wanted else "search"), "U", on=wanted):
            machines.search(ruin, not wanted)
    elif (engine := repairable(town, ruin)) and not engine.works:
        ready = engine.ordered or engine.done or machines.kits >= engine.needs
        if bar.add("improve", tr("repair_on" if engine.ordered else "repair", engine.needs, machines.kits), "U", on=engine.ordered, dim=not ready):
            engine.order(not engine.ordered)


def draw_pipe(game, bar, tr, town, line):
    """The valve of a pipe, which goes from a position to the next, and the way to take the pipe back."""
    names = list(VALVES)
    if bar.add("valve", tr("valve_" + line.valve), "U", on=line.valve != "open"):
        line.valve = names[(names.index(line.valve) + 1) % len(names)]
        town.pipes.changes += 1
    if bar.add("give_up", tr("take_pipe"), "X"):
        town.unlay(line)
        game.chosen = None


def let_through(tr, belt):
    return tr("belt_all" if belt.choice == "all" else belt.choice)


def draw_belt(game, bar, tr, town, belt):
    """What a conveyor lets through, from a kind to the next, and the way to take it down."""
    if bar.add("priorities", tr("belt_choice", let_through(tr, belt)), "U", on=belt.choice != "all"):
        belt.choice = CHOICES[(CHOICES.index(belt.choice) + 1) % len(CHOICES)]
    if bar.add("give_up", tr("take_belt"), "X"):
        town.belts.remove(belt)
        game.chosen = None


def draw_care(bar, tr, machines, engine):
    """The maintenance of an engine, once it is of use."""
    if engine.cared or engine.state < TIRED:
        if bar.add("kit", tr("no_care" if engine.cared else "care", machines.kits), on=engine.cared, dim=not engine.cared and not machines.kits):
            engine.care(not engine.cared)


def draw_loader(game, bar, tr, machines):
    """What the loader is asked for."""
    if bar.add("mound", tr("to_mound"), "U", on=machines.digging and machines.target is not None):
        game.clear()
        game.placing = MOUND
    if bar.add("gravel", tr("to_stores"), "V", on=machines.digging and machines.target is None):
        machines.dump_at(None)
    if machines.digging and bar.add("give_up", tr("stop_loader"), "X"):
        machines.digging = False


def draw_hauler(bar, tr, lorry):
    """Whether the lorry goes to the mountain."""
    if bar.add("give_up" if lorry.hauling else "mixed_waste", tr("stop_hauler" if lorry.hauling else "start_hauler"), "U", on=lorry.hauling):
        lorry.hauling = not lorry.hauling


def draw_excavator(game, bar, tr, machines):
    """Whether the excavator digs, and the basins to order for it."""
    digger = machines.excavator
    if bar.add("give_up" if digger.digging else "spade", tr("stop_excavator" if digger.digging else "start_excavator"), "U", on=digger.digging):
        digger.digging = not digger.digging
    if bar.add("basin", tr("basin"), "V"):
        game.clear()
        game.placing = BASIN


def describe_pipe(tr, town, line):
    return tr("pipe_there", line.long, tr(town.pipes.state(line), 100 * line.done / line.pieces))


def growing(tr, town, x, z):
    """The pipe, the water or the plant of a place, in a few words, or nothing."""
    if line := town.pipes.near(x, z):
        return " · " + describe_pipe(tr, town, line)
    if (number := town.zones.near(x, z)) is not None and town.zones.states[number] != OPEN:
        return " · " + describe_zone(tr, town.zones, number)
    if (number := town.craters.near(x, z)) is not None:
        return tr("crater_there")
    if on_road(x, z):
        number = min(range(len(here.ROAD_PIECES)), key=lambda n: math.dist(here.ROAD_PIECES[n][:2], (x, z)))
        return tr("road_firmed" if number in town.road.firm else "road_soft" if number in town.road.cleared and number in here.ROAD_SOFT else "road_free" if number in town.road.cleared
                  else "road_waste" if town.road.blocked(number) else "road_stones")
    if inside(x, z):
        number = min(range(len(here.SOILED_SPOTS)), key=lambda n: math.dist(here.SOILED_SPOTS[n], (x, z)))
        risk = town.soil.risk[number]
        return tr("soil_unknown") if number not in town.soil.known else tr("soil_risk", risk, tr("soil_bad" if risk > WORST else "soil_poor" if risk > CLEAN else "soil_good"))
    if (number := town.slopes.near(x, z)) is not None:
        slopes = town.slopes
        return tr("slope_unknown" if number not in slopes.known else "stream_known" if number >= slopes.steep else "slope_held" if number in slopes.held else "slope_bare")
    if town.mountain.holds(x, z):
        return tr("mountain_there", max(1., town.mountain.over(x, z)))
    if any(math.dist(way[0], (x, z)) < 6 for way in here.DITCHES) and town.mountain.left:
        return tr("source_there")
    if any(math.dist(piece[:2], (x, z)) < 2.2 for piece, _ in town.ditches.spots):
        return tr("ditch_there")
    for number, spot in enumerate(here.GAUGES):
        if math.dist(spot, (x, z)) < 3:
            return tr("gauge_there" if number in town.river.known else "gauge_unknown", town.river.left)
    for number, crop in enumerate(here.WILD):
        if math.dist(town.stands.spot(number), (x, z)) < 10:
            return tr("stand_there", tr(crop), 100 * town.stands.share[number]) if number in town.stands.known else tr("stand_unknown")
    if here.BROOK and any(math.dist(piece[:2], (x, z)) < 3 for piece in here.OUTLET):
        return tr("stream_there", town.river.left) if town.river.runs else tr("stream_dry")
    for basin in town.terrain.basins:
        if math.dist((basin.x, basin.z), (x, z)) < RADIUS:
            return tr("basin_holds", basin.volume, basin.most) if basin.dug else tr("basin_rises", 100 * basin.done / basin.effort)
    if near_pond(x, z) and depth(town.terrain, x, z) > 0:
        lake = town.lake
        return tr("lake_there", tr("lake_muddy" if lake.mud > .5 else "lake_cloudy" if lake.mud > .22 else "lake_limpid"), 100 * lake.quality)
    if math.dist((x, z), here.SPRING) < 3:
        return tr("spring_there" if town.lake.runs else "spring_blocked")
    near = min((plant for plant in town.plants if plant.kind != "rock"), key=lambda plant: math.dist((plant.x, plant.z), (x, z)), default=None)
    if near is None or math.dist((near.x, near.z), (x, z)) > 2.5:
        if any(math.dist(place, (x, z)) < here.ALIVE for place in here.REFUGES):
            return tr("refuge_there")
        left = town.grass.low.get((int(x // TILE), int(z // TILE)), 0.)
        return tr("grass_low", left) if left > HIGH else ""
    stage = "ripe" if near.ripe else "young" if near.grown > .3 else "seedling"
    water = "" if near.wet < 0 or near.ripe else tr("thirsty" if town.watering.thirsty(near) else "watered")
    use = tr("gives_wood", timber(near)) + (tr("gives_seeds") if town.forest.good("gather", near) else "") if near.grown > .3 else ""
    return tr("growing", tr(near.kind), tr(stage), 100 * near.grown) + water + use


def describe_engine(tr, town, machines, digger, number):
    """What an engine does."""
    if machines.engines[number] is machines.hauler:
        lorry = machines.hauler
        return tr("hauler_state", tr("hauler_full" if lorry.held and not lorry.running and not lorry.target else "hauler_" + lorry.phase), lorry.carried)
    if number > 2:
        return tr(machines.engines[number].name + "_state")
    if number == 2:
        line = town.pipes.motored
        return tr("motor_state", tr(town.pipes.state(line), 100 * line.done / line.pieces) if line else tr("motor_free"))
    if number:
        left = sum(not basin.dug for basin in town.terrain.basins)
        return tr("excavator_state", tr("excavator_" + digger.phase), digger.moved, left) if left or digger.running else tr("excavator_idle", digger.moved)
    return tr("loader_state", tr("loader_" + machines.phase), machines.moved, sum(machines.heaps.values()))


def worn(tr, engine):
    """The energy an engine has left, and how it is."""
    return tr("engine_state", engine.energy, engine.tank, engine.state) + (tr("engine_low") if not engine.able else tr("engine_slow") if engine.pace < 1 else "")


def describe(tr, town, chosen):
    """What is chosen, in a line."""
    kind, number = chosen
    if kind == "animal":
        grazes = tr("grass_there", 100 * town.grass.share) if number in EATS else ""
        return tr("animals_there", tr(number), town.animals.number(number), tr("lives_" + number)) + grazes
    if kind == "pipe":
        text = describe_pipe(tr, town, town.pipes.lines[number])
        return text[0].upper() + text[1:] + tr("valve_is", tr("valve_at_" + town.pipes.lines[number].valve))
    if kind == "belt":
        belt = town.belts.lines[number]
        return tr("belt_state", belt.long, tr("belt_runs" if belt.moving else "belt_rests") if belt.runs else tr("belt_rises", belt.done, belt.pieces), let_through(tr, belt), belt.carried)
    if kind == "commands":
        return tr("commands_help")
    if kind in ("contracts", "missions", "knowledge", "priorities", "journal"):
        return tr(kind + "_help")
    if kind == "machine":
        machines, digger = town.machines, town.machines.excavator
        engine = machines.engines[number]
        return describe_engine(tr, town, machines, digger, number) + worn(tr, engine)
    if kind == "zone":
        return describe_zone(tr, town.zones, number)
    if kind == "tank":
        return tr("tank_help")
    if kind == "agent":
        agent = town.agents[number]
        tool = tr("with_tool", tr(agent.tool)) if agent.ready else ""
        return tr("agent", agent.name, doing(tr, town, agent), tool, agent.carried, agent.limit) + (tr("is_parched") if agent.thirst >= PARCHED else tr("is_hungry") if agent.hunger >= HUNGRY else "")
    if kind == "ruin":
        name = tr(here.RUINS[number].kind)
        if (engine := repairable(town, number)) and engine.works:
            return tr(engine.name + "_state") + (worn(tr, engine) if engine.name == "sawmill" else "")
        if engine:
            return tr("engine_repaired", tr(engine.name), 100 * engine.done / engine.effort) if engine.ordered else tr(engine.name + "_waits", engine.needs, town.machines.kits)
        if number in here.SEARCHED and number not in town.machines.searched and not town.whole[number]:
            return tr("kept", name, tr("may_hold"))
        if number in town.machines.heaps:
            return tr("kept", name, tr("heap_left", town.machines.heaps[number]))
        if not town.whole[number]:
            return tr("kept", name, tr(KEPT[here.RUINS[number].kind]))
        if here.RUINS[number].kind in TREES:
            return tr("snag", town.holding[number], tools_for(tr, "ruin"))
        return tr("ruin", name, town.holding[number], town.whole[number], tools_for(tr, "ruin")) + (tr("holds_part_" + here.RUINS[number].kind) if number in here.SEARCHED and number not in town.machines.searched else "")
    if kind == "place":
        return describe_place(tr, town, town.yard.places[number])
    item = town.items[number]
    return tr("item", tr(item.kind), item.kg, tools_for(tr, item.kind), tr("wanted") if item.marked else tr("not_wanted"))


def bettered(tr, town, place):
    """The improvement of a building, in a few words, or nothing."""
    if place.improved:
        return tr("is_improved")
    if works := town.works_on(place):
        return tr("works_wait", amounts(tr, works.missing)) if works.missing else tr("works_rise", 100 * works.done / works.plan.effort)
    return ""


def draw_improve(bar, tr, town, place):
    """The button which has a building improved, or not any more, or tells what must be learned first."""
    if place.kind not in IMPROVEMENTS or place.improved:
        return
    works, better = town.works_on(place), IMPROVEMENTS[place.kind]
    known = better.knowledge in town.learned.known
    label = tr("stop_works") if works else f"{tr('better_' + place.kind)} ({amounts(tr, better.cost)})" if known else tr("learn_first", tr("know_" + better.knowledge))
    if bar.add("improve", label, "U", on=bool(works), dim=not known):
        town.give_up(works) if works else town.improve(place)


def draw_herd(bar, tr, town, pen):
    """The kinds which can be raised in a pen, and the way to let them go."""
    if not isinstance(pen, Pen):
        return
    if pen.number:
        if bar.add("give_up", tr("let_go", tr(pen.animal)), "X"):
            town.herds.tame(pen, None)
        return
    for animal, kind in RAISED.items():
        refused, on = town.herds.refusal(animal), pen.animal == animal
        label = tr("too_few_of", tr(animal), town.animals.number(animal), kind.wild) if refused else tr("tame", tr(animal), tr("gives_" + animal))
        if bar.add(animal, label, on=on, dim=bool(refused)):
            town.herds.tame(pen, None if on else animal)


def draw_removal(game, bar, tr, town, place):
    """The button which has a building taken down, or not any more."""
    going, refused = removal.under_way(town, place), removal.refusal(town, place)
    if refused == "not_removable":
        return
    label = tr("keep_building") if going else tr(refused) if refused else tr("take_down")
    if bar.add("take_apart", label, "X", on=bool(going), dim=bool(refused)) and not refused:
        if going:
            town.give_up(going)
        else:
            town.take_down(place)


def describe_garden(tr, town, garden):
    """Both beds, then what lies there."""
    states = [tr("bed_bare") if not bed.sown else tr("bed_ripe") if bed.ripe else tr("bed_grows", 100 * bed.age / DAYS) + (tr("thirsty") if town.watering.thirsty(bed) else "")
              for bed in garden.beds]
    return tr("garden_holds", " · ".join(states), garden.total)


def describe_field(tr, town, field):
    """What grows there, how rich it is, then what lies there."""
    if field.crop:
        state = tr("field_ripe", tr(field.crop)) if field.ripe else tr("field_grows", tr(field.crop), 100 * field.age / RIPENS) + tr("field_fed" if field.watered else "field_dry" if field.wet <= 0 else "nothing_more")
    else:
        state = tr("field_rests" if field.choice == FALLOW else "field_waits" if not any(town.cereals.lots.values()) else "field_bare")
    return tr("field_holds", state, 100 * field.rich, tr("sow_" + field.choice), field.total)


def describe_pen(tr, town, pen):
    """Who lives there, what they have to eat and to drink, then what is missing."""
    if not pen.animal:
        return tr("pen_empty")
    who = tr("herd_there", tr(pen.animal), pen.number, RAISED[pen.animal].most) if pen.number else tr("herd_comes", tr(pen.animal), 100 * pen.trust / TRUST)
    gives = tr("herd_gives", pen.food, pen.total) if pen.number else ""
    lacks = town.herds.lacks(pen)
    return tr("pen_holds", who, pen.hay, RACK, 1000 * pen.water, 1000 * TROUGH) + gives + (tr("pen_lacks", tr(lacks)) if lacks else "")


def describe_place(tr, town, place):
    if place.built and isinstance(place, Garden):
        return describe_garden(tr, town, place)
    if place.built and isinstance(place, Nursery):
        growing = [tray[0] for tray in place.trays if tray]
        return tr("nursery_holds", len(growing), TRAYS, ", ".join(f"{tr(kind)} {growing.count(kind)}" for kind in dict.fromkeys(growing)) or tr("nothing"))
    if place.built and place.kind in ("composter", "vault", "lookout"):
        held = place.held.get
        return tr(place.kind + "_holds", *{"composter": (held("organic_waste", 0), held("compost", 0)), "vault": (held("soiled_earth", 0), held("inert_residue", 0), place.capacity)}.get(place.kind, ()))
    if place.built and isinstance(place, Field):
        return describe_field(tr, town, place)
    if place.built and isinstance(place, Mill):
        state = "mill_dry" if not town.river.share else "mill_grinds" if place.grinding else "mill_lights" if place.choice != "flour" else "mill_waits"
        return tr("mill_holds", tr(state, place.gives(town.river.share)), place.held.get("grain", 0), place.held.get("flour", 0), town.records["flour"])
    if place.built and place.kind == "bakery":
        return tr("bakery_holds", place.held.get("flour", 0), place.held.get("bread", 0), town.records["bread"])
    if place.built and place.kind == "washer":
        state = "washer_runs" if place.running else "washer_dark" if place.held.get("soiled_earth", 0) >= 10 else "washer_waits"
        return tr("washer_holds", tr(state), place.held.get("soiled_earth", 0), place.held.get("gravel", 0), town.records["washed"])
    if place.built and place.kind == "seed_bank":
        return tr("bank_holds", ", ".join(tr("amount_of", tr(crop), lots) for crop, lots in town.cereals.lots.items()))
    if place.kind == "recycler":
        waste = place.held.get("mixed_waste", 0)
        state = "recycler_runs" if town.industry.running else "recycler_dark" if waste else "recycler_waits"
        return tr("recycler_holds", tr(state), waste, amounts(tr, {kind: kg for kind, kg in place.held.items() if kind != "mixed_waste"}) or tr("nothing"))
    if place.built and place.kind in ("solar", "garage", "battery", "wheel"):
        energy = town.energy
        return tr(place.kind + "_holds", energy.power, energy.stock, energy.capacity)
    if place.built and isinstance(place, Pen):
        return describe_pen(tr, town, place)
    if place.built and isinstance(place, Market):
        return tr("market_holds", town.trade.credits, amounts(tr, place.held) or tr("nothing"))
    if place.built and isinstance(place, Tower):
        return tr("tower_holds", place.tank.volume, place.tank.holds) + bettered(tr, town, place)
    if place.built and place.kind in ("shelter", "quarters"):
        return tr("shelter_holds", town.arrivals.sleepers(place), len(town.agents), town.arrivals.beds) + bettered(tr, town, place)
    if place.built and isinstance(place, RainSheet):
        water = town.receiver(place.x, place.z, place.turn)
        return tr("sheet_fills", tr("the_barrels" if water is town.watering.barrels else "the_hollow"), 1000 * CAUGHT)
    if place.built and isinstance(place, Workshop):
        orders = ", ".join(tr("ordered", tr(name), place.orders.count(name)) for name in dict.fromkeys(place.orders)) or tr("no_order")
        lacking = tr("lacking", amounts(tr, {kind: place.lacking(kind) for kind in place.wanted})) if place.wanted else ""
        return tr("shop", tr(place.kind), orders, lacking, amounts(tr, place.held) or tr("nothing")) + bettered(tr, town, place)
    if place.built:
        return tr("holds", tr(place.kind if place.kind != "depot" else "first_depot"), place.total, place.capacity, amounts(tr, place.held) or tr("nothing")) + bettered(tr, town, place)
    if place.missing:
        return tr("site_waits", tr(place.kind), amounts(tr, place.missing))
    return tr("site_rises", tr(place.kind), 100 * place.done / place.plan.effort)
