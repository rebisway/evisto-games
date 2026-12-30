"""A game as numbers, texts, lists and dictionaries, and back. Nothing of the picture is kept: it is made again."""
from .agents import TOOLS
from .clock import SPEEDS
from .debris import KINDS, Item
from .model import World
from .navigation import Route

FORMAT = 1                  # grows when an older game cannot be read as it is any more
CLOCK = "tick", "pending_ticks", "speed", "paused"
CAMERA = "x", "y", "z", "yaw", "pitch", "distance", "wanted"
ITEM = "kind", "look", "x", "z", "turn", "kg", "marked", "gone"
AGENT = "x", "z", "heading", "state", "along", "before", "goal", "tool", "ready", "done", "load"
STATES = "rest", "home", "fetch", "walk", "work", "deliver", "stuck"


def values(thing, names):
    return {name: getattr(thing, name) for name in names}


def pack(world, camera):
    """What to write. The people hold the reservations: the room kept in the depot and the owners of the tools follow."""
    town, terrain = world.settlement, world.terrain
    agents = [{**values(agent, AGENT), "load": dict(agent.load), "item": agent.item.id if agent.item else None,
               "route": [agent.route.points, agent.route.short] if agent.route else None} for agent in town.agents]
    return {"format": FORMAT, "scene": world.scene.id, "seed": world.scene.seed, "clock": values(world.clock, CLOCK),
            "camera": values(camera, CAMERA), "relief": [[*corner, terrain.corner(*corner)] for corner in sorted(terrain.moved)],
            "depot": dict(town.depot.held), "items": [[getattr(item, name) for name in ITEM] for item in town.items], "agents": agents}


def unpack(saved, camera):
    """The world of a saved game, the camera being put back. A ValueError, and nothing changed, when it cannot be read."""
    try:
        world = World()
        if (saved["format"], saved["scene"], saved["seed"]) != (FORMAT, world.scene.id, world.scene.seed):
            raise ValueError("Saved by another version of the game")
        restore(world, saved)
        view = {name: float(saved["camera"][name]) for name in CAMERA}
    except (KeyError, IndexError, TypeError, AttributeError) as error:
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
    if saved["relief"]:
        town.paths.update()
    town.minutes = clock.minutes
    town.items = [Item(n, **dict(zip(ITEM, item, strict=True))) for n, item in enumerate(saved["items"])]
    if any(item.kind not in KINDS or not 0 <= item.look < KINDS[item.kind][3] for item in town.items):
        raise ValueError("Unknown waste")
    town.depot.held = dict(saved["depot"])
    for agent, kept in zip(town.agents, saved["agents"], strict=True):
        for name in AGENT:
            setattr(agent, name, kept[name])
        agent.goal = agent.goal and tuple(agent.goal)
        if agent.state not in STATES or agent.tool and agent.tool not in TOOLS:
            raise ValueError("Unknown work")
        if kept["route"]:
            points, short = kept["route"]
            agent.route = Route([tuple(point) for point in points])
            agent.route.short = short
        if agent.tool:
            town.tools[agent.tool] = agent.id
        coming = agent.carried
        if kept["item"] is not None:
            agent.item = town.items[kept["item"]]
            agent.item.agent = agent.id
            coming += agent.item.kg
        town.depot.expect(coming)
    town.free_waste()
    town.reason = town.why()
