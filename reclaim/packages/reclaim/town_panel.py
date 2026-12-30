"""What the header and the footer tell about the depot, the inhabitants and the waste."""
from .agents import CARRY, TOOLS
from .ruins import RUINS


def doing(tr, town, agent):
    if agent.state == "rest" and town.sleeping:
        return tr("sleep")
    return tr(agent.state)


def draw_town(game, ui, tr):
    """Collecting, the depot, and a button for each inhabitant."""
    town = game.world.settlement
    if ui.button(tr("collecting" if game.collecting else "collect")) or ui.key("c"):
        game.collecting = not game.collecting
        game.selected = game.chosen = None
    ui.same_line()
    ui.text(tr("depot", town.depot.total, town.depot.capacity, town.left))
    for agent in town.agents:
        ui.same_line()
        if ui.button(tr("person", agent.name, doing(tr, town, agent))):
            game.chosen, game.selected, game.collecting = ("agent", agent.id), None, False
            game.camera.x, game.camera.z = agent.x, agent.z


def describe(tr, town, chosen):
    """What is chosen, in a line."""
    kind, number = chosen
    if kind == "agent":
        agent = town.agents[number]
        tool = tr("with_tool", tr(agent.tool)) if agent.ready else ""
        return tr("agent", agent.name, doing(tr, town, agent), tool, agent.carried, CARRY)
    if kind == "ruin":
        return tr(RUINS[number].kind)
    item = town.items[number]
    tools = ", ".join(tr(name) for name, (_, kinds) in TOOLS.items() if item.kind in kinds)
    return tr("item", tr(item.kind), item.kg, tools, tr("wanted") if item.marked else tr("not_wanted"))
