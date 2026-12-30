"""What the header and the footer tell about the depot, the inhabitants and the waste."""
import math

from .agents import CARRY, TOOLS
from .planting import Spot
from .ruins import RUINS
from .salvage import KEPT


def doing(tr, town, agent):
    if agent.state == "rest" and town.sleeping:
        return tr("sleep")
    if agent.state == "work" and isinstance(agent.item, Spot):
        return tr("planting")
    if agent.state == "work" and agent.item and not agent.item.loose:
        return tr("dismantle")
    return tr(agent.state)


def draw_town(game, ui, tr):
    """Collecting, the depot, and a button for each inhabitant."""
    town = game.world.settlement
    if ui.button(tr("collecting" if game.collecting else "collect")) or ui.key("c"):
        game.collecting, game.planting = not game.collecting, None
        game.selected = game.chosen = None
    ui.same_line()
    draw_seeds(game, ui, tr)
    ui.same_line()
    ui.text(tr("depot", town.depot.total, town.depot.capacity, town.left))
    for agent in town.agents:
        ui.same_line()
        if ui.button(tr("person", agent.name, doing(tr, town, agent))):
            game.chosen, game.selected, game.collecting = ("agent", agent.id), None, False
            game.planting = None
            game.camera.x, game.camera.z, game.camera.approach = agent.x, agent.z, None
            if game.visit.view == "fly":
                game.visit.fly_to(town.terrain, agent.x, agent.z)
            elif game.visit.view:
                game.visit.follow(town, agent.id)
    if game.chosen and game.chosen[0] == "ruin":
        draw_order(ui, tr, town, game.chosen[1])


def draw_seeds(game, ui, tr):
    """Planting, and the seed in the hand."""
    nature = game.world.settlement.nature
    kinds = list(nature.seeds)
    if ui.button(tr("stop_planting") if game.planting else tr("plant", sum(nature.seeds.values()))) or ui.key("v"):
        game.planting = None if game.planting else next((kind for kind in kinds if nature.seeds[kind]), kinds[0])
        game.collecting, game.selected, game.chosen, game.refused = False, None, None, None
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
    """What grows at a place, in a few words, or nothing."""
    near = min((plant for plant in town.plants if plant.kind != "rock"), key=lambda plant: math.dist((plant.x, plant.z), (x, z)), default=None)
    if near is None or math.dist((near.x, near.z), (x, z)) > 2.5:
        return ""
    stage = "ripe" if near.ripe else "young" if near.grown > .3 else "seedling"
    return tr("growing", tr(near.kind), tr(stage), 100 * near.grown)


def describe(tr, town, chosen):
    """What is chosen, in a line."""
    kind, number = chosen
    if kind == "agent":
        agent = town.agents[number]
        tool = tr("with_tool", tr(agent.tool)) if agent.ready else ""
        return tr("agent", agent.name, doing(tr, town, agent), tool, agent.carried, CARRY)
    if kind == "ruin":
        name = tr(RUINS[number].kind)
        if not town.whole[number]:
            return tr("kept", name, tr(KEPT[RUINS[number].kind]))
        return tr("ruin", name, town.holding[number], town.whole[number], tools_for(tr, "ruin"))
    item = town.items[number]
    return tr("item", tr(item.kind), item.kg, tools_for(tr, item.kind), tr("wanted") if item.marked else tr("not_wanted"))
