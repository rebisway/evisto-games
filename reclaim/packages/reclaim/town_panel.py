"""What the header and the footer tell about the depot, the inhabitants and the waste."""
import math

from .agents import TOOLS
from .basins import RADIUS
from .chores import Build, Craft, Dig, Haul, Sort, Water
from .places import PLANS, TO_BUILD
from .planting import Spot
from .ruins import RUINS
from .salvage import KEPT
from .watering import THIRSTY
from .workshop import Workshop

BASIN = "basin"             # what is in the hand when a hollow is to be dug
EIGHTH = math.tau / 8       # turn of a place in the hand


def doing(tr, town, agent):
    if agent.state == "rest" and town.sleeping:
        return tr("sleep")
    if agent.state == "work" and isinstance(agent.item, Spot):
        return tr("planting")
    if agent.state == "work" and isinstance(agent.item, Craft):
        return tr("crafting")
    if isinstance(agent.item, Water):
        return tr("watering" if agent.item.full else "to_water")
    if agent.state == "work" and isinstance(agent.item, Dig):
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
    if bar.add("collect", tr("collecting" if game.collecting else "collect"), "C", on=game.collecting):
        game.collecting, game.planting, game.placing = not game.collecting, None, None
        game.selected = game.chosen = None
    draw_seeds(game, bar, tr)
    draw_build(game, bar, tr)
    if game.placing or game.planting:       # their choices take the room of the rest
        return
    if town.yard.workshops:
        draw_shop(game, bar, tr, town.yard)
    if game.chosen and game.chosen[0] == "ruin":
        draw_order(bar, tr, town, game.chosen[1])
    if game.chosen and game.chosen[0] == "place" and not town.yard.places[game.chosen[1]].built:
        if bar.add("give_up", tr("give_up"), "X"):
            town.give_up(town.yard.places[game.chosen[1]])
            game.chosen = None
    bar.gap()
    for agent in town.agents:
        if bar.person(agent.id, agent.name, doing(tr, town, agent), game.chosen == ("agent", agent.id)):
            game.chosen, game.selected, game.collecting = ("agent", agent.id), None, False
            game.planting = game.placing = None
            game.camera.x, game.camera.z, game.camera.approach = agent.x, agent.z, None
            if game.visit.view == "fly":
                game.visit.fly_to(town.terrain, agent.x, agent.z)
            elif game.visit.view:
                game.visit.follow(town, agent.id)


def chosen_shop(game):
    """The workshop which is chosen, or None."""
    kind, number = game.chosen or (None, 0)
    place = game.world.settlement.yard.places[number] if kind == "place" else None
    return place if place in game.world.settlement.yard.workshops else None


def draw_shop(game, bar, tr, yard):
    """The way to the workshop, whose window opens beside the scene, see shop_window.py."""
    shop = chosen_shop(game)
    if bar.add("craft_shop", tr("leave_shop" if shop else "craft_shop"), "H", on=bool(shop), badge=str(sum(len(one.orders) for one in yard.workshops) or "")):
        following = None if shop else ("place", yard.places.index(yard.workshops[0]))
        game.clear()
        game.chosen = following


def amounts(tr, kilograms):
    """Kilograms of several kinds, in words, without the unit: a line has little room."""
    return ", ".join(tr("amount", tr(kind), kg) for kind, kg in kilograms.items())


def draw_build(game, bar, tr):
    """Building: a button for each place, with what it asks for."""
    if bar.add("build", tr("stop_building" if game.placing else "build"), "O", on=bool(game.placing)):
        kind = None if game.placing else TO_BUILD[0]
        game.clear()
        game.placing = kind
    if game.placing:
        bar.gap()
        for kind in (*TO_BUILD, BASIN):
            cost = f" ({amounts(tr, PLANS[kind].cost)})" if kind in PLANS else ""
            if bar.add(kind, tr(kind) + cost, on=kind == game.placing):
                game.placing = kind
        if game.placing != BASIN and bar.add("turn_place", tr("turn_place"), "X"):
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
        if bar.ui.key("b"):
            game.planting = kinds[(kinds.index(game.planting) + 1) % len(kinds)]
        bar.gap()


def tools_for(tr, task):
    return ", ".join(tr(name) for name, (_, tasks) in TOOLS.items() if task in tasks)


def draw_order(bar, tr, town, ruin):
    """The button which has a ruin taken apart, or not any more."""
    if not town.whole[ruin]:
        return
    ordered = town.ordered(ruin)
    if bar.add("take_apart", tr("leave_ruin" if ordered else "take_apart"), "X", on=ordered):
        town.take_apart(ruin, not ordered)


def growing(tr, town, x, z):
    """The water or the plant of a place, in a few words, or nothing."""
    for basin in town.terrain.basins:
        if math.dist((basin.x, basin.z), (x, z)) < RADIUS:
            return tr("basin_holds", basin.volume, basin.most) if basin.dug else tr("basin_rises", 100 * basin.done / basin.effort)
    near = min((plant for plant in town.plants if plant.kind != "rock"), key=lambda plant: math.dist((plant.x, plant.z), (x, z)), default=None)
    if near is None or math.dist((near.x, near.z), (x, z)) > 2.5:
        return ""
    stage = "ripe" if near.ripe else "young" if near.grown > .3 else "seedling"
    water = "" if near.wet < 0 or near.ripe else tr("thirsty" if town.watering.thirsty(near) else "watered")
    return tr("growing", tr(near.kind), tr(stage), 100 * near.grown) + water


def describe(tr, town, chosen):
    """What is chosen, in a line."""
    kind, number = chosen
    if kind == "agent":
        agent = town.agents[number]
        tool = tr("with_tool", tr(agent.tool)) if agent.ready else ""
        return tr("agent", agent.name, doing(tr, town, agent), tool, agent.carried, agent.limit)
    if kind == "ruin":
        name = tr(RUINS[number].kind)
        if not town.whole[number]:
            return tr("kept", name, tr(KEPT[RUINS[number].kind]))
        return tr("ruin", name, town.holding[number], town.whole[number], tools_for(tr, "ruin"))
    if kind == "place":
        return describe_place(tr, town.yard.places[number])
    item = town.items[number]
    return tr("item", tr(item.kind), item.kg, tools_for(tr, item.kind), tr("wanted") if item.marked else tr("not_wanted"))


def describe_place(tr, place):
    if place.built and isinstance(place, Workshop):
        orders = ", ".join(tr("ordered", tr(name), place.orders.count(name)) for name in dict.fromkeys(place.orders)) or tr("no_order")
        lacking = tr("lacking", amounts(tr, {kind: place.lacking(kind) for kind in place.wanted})) if place.wanted else ""
        return tr("shop", tr(place.kind), orders, lacking, amounts(tr, place.held) or tr("nothing"))
    if place.built:
        return tr("holds", tr(place.kind if place.kind != "depot" else "first_depot"), place.total, place.capacity, amounts(tr, place.held) or tr("nothing"))
    if place.missing:
        return tr("site_waits", tr(place.kind), amounts(tr, place.missing))
    return tr("site_rises", tr(place.kind), 100 * place.done / place.plan.effort)
