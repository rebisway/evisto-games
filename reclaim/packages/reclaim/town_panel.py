"""What the header and the footer tell about the depot, the inhabitants and the waste."""
import math

from .agents import TOOLS
from .basins import RADIUS
from .chores import Build, Craft, Dig, Haul, Sort, Water
from .places import TO_BUILD
from .planting import Spot
from .ruins import RUINS
from .salvage import KEPT
from .watering import THIRSTY
from .workshop import RECIPES, Workshop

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


def draw_town(game, ui, tr):
    """Collecting, the depot, and a button for each inhabitant."""
    town = game.world.settlement
    if chosen_shop(game):       # it takes the whole width
        draw_shop(game, ui, tr, town.yard)
        return
    if ui.button(tr("collecting" if game.collecting else "collect")) or ui.key("c"):
        game.collecting, game.planting, game.placing = not game.collecting, None, None
        game.selected = game.chosen = None
    ui.same_line()
    draw_seeds(game, ui, tr)
    ui.same_line()
    draw_build(game, ui, tr)
    if game.placing:            # no width left for the rest
        return
    if game.chosen and game.chosen[0] == "ruin":
        draw_order(ui, tr, town, game.chosen[1])
    if game.chosen and game.chosen[0] == "place" and not town.yard.places[game.chosen[1]].built:
        ui.same_line()
        if ui.button(tr("give_up")) or ui.key("x"):
            town.give_up(town.yard.places[game.chosen[1]])
            game.chosen = None
    if town.yard.workshops:
        ui.same_line()
        draw_shop(game, ui, tr, town.yard)
    ui.same_line()
    ui.text(tr("depot", town.yard.total, town.yard.capacity, town.left))
    for agent in town.agents:
        ui.same_line()
        if ui.button(tr("person", agent.name, doing(tr, town, agent))):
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


def draw_shop(game, ui, tr, yard):
    """The way to the workshop, then what can be made there with what it takes, in orange when the camp has not enough of it."""
    shop = chosen_shop(game)
    if ui.button(tr("leave_shop" if shop else "craft_shop") + " (H)") or ui.key("h"):
        following = None if shop else ("place", yard.places.index(yard.workshops[0]))
        game.clear()
        game.chosen = following
    if not shop:
        return
    for name, recipe in RECIPES.items():
        ui.same_line()
        if ui.button(tr("make", tr(name), shop.orders.count(name))):
            yard.order(shop, name)
        if shop.orders.count(name):
            ui.same_line()
            if ui.button("−##" + name):
                shop.cancel(name)
        ui.same_line()
        ui.text(amounts(tr, recipe.inputs), color="#9BC48A" if yard.enough(name) else "#E8A33D")


def amounts(tr, kilograms):
    """Kilograms of several kinds, in words, without the unit: a line has little room."""
    return ", ".join(tr("amount", tr(kind), kg) for kind, kg in kilograms.items())


def draw_build(game, ui, tr):
    """Building: a button for each place, with what it asks for."""
    if ui.button(tr("stop_building" if game.placing else "build")) or ui.key("o"):
        kind = None if game.placing else TO_BUILD[0]
        game.clear()
        game.placing = kind
    if game.placing:
        for kind in (*TO_BUILD, BASIN):
            ui.same_line()
            if ui.button(("» " if kind == game.placing else "") + tr(kind)):
                game.placing = kind
        if game.placing == BASIN:
            return
        ui.same_line()
        if ui.button(tr("turn_place")) or ui.key("x"):
            game.turn = (game.turn + EIGHTH) % math.tau


def draw_seeds(game, ui, tr):
    """Planting, and the seed in the hand."""
    nature = game.world.settlement.nature
    kinds = list(nature.seeds)
    if ui.button(tr("stop_planting") if game.planting else tr("plant", sum(nature.seeds.values()))) or ui.key("v"):
        game.planting = None if game.planting else next((kind for kind in kinds if nature.seeds[kind]), kinds[0])
        game.collecting, game.selected, game.chosen, game.placing, game.refused = False, None, None, None, None
    if game.planting:
        ui.same_line()
        if ui.button(tr("seed", tr(game.planting), nature.seeds[game.planting])) or ui.key("b"):
            game.planting = kinds[(kinds.index(game.planting) + 1) % len(kinds)]


def tools_for(tr, task):
    return ", ".join(tr(name) for name, (_, tasks) in TOOLS.items() if task in tasks)


def draw_order(ui, tr, town, ruin):
    """The button which has a ruin taken apart, or not any more."""
    if not town.whole[ruin]:
        return
    ordered = town.ordered(ruin)
    ui.same_line()
    if ui.button(tr("leave_ruin" if ordered else "take_apart")) or ui.key("x"):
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
