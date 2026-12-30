"""Drawing of the pipes and of their pumps."""
from array import array
import math

from . import models_yard
from .place_view import TINT
from .shapes import THING
from .turns import pitch, product, yaw

HIGH = .06                  # metres of the middle of a pipe above the ground


def along(terrain, line):
    """The 8 numbers of each metre of a line."""
    points = [(x, terrain.height(x, z) + HIGH, z) for x, z in line.steps()]
    for a, b in zip(points, points[1:]):
        size = math.dist(a, b)
        if size > 1e-3:
            turn = product(yaw(math.atan2(b[0] - a[0], b[2] - a[2])), pitch(-math.asin((b[1] - a[1]) / size)))
            yield *a, size, *turn


def element(make, places, tint=0):
    return {"model": make, "transforms": array("f", places), "color": THING, "params": (1, tint, 0, 0), "pick": False}, None


class PipeView:
    def __init__(self):
        self.forget()

    def forget(self):
        self.shown, self.kept = None, []

    def draws(self, things, ui, town, points):
        """All the lines, what is not laid yet being tinted, and the one which goes through the clicked `points`."""
        pipes, terrain = town.pipes, town.terrain
        state = pipes.changes, terrain.version
        if self.shown != state:
            self.shown, self.kept = state, []
            laid, planned = [], []
            for line in pipes.lines:
                metres = list(along(terrain, line))
                done = len(metres) * line.done // line.pieces
                laid += metres[:done]
                planned += metres[done:]
            for metres, tint in ((laid, 0), (planned, TINT)):
                if metres:
                    self.kept.append(element(models_yard.pipe, [v for metre in metres for v in metre], tint))
        found = list(self.kept)
        if len(points) > 1 and math.dist(*points[-2:]) > .1:
            found.append(element(models_yard.pipe, [v for metre in along(terrain, pipes.drawn(points)) for v in metre], TINT))
        for line in pipes.lines:
            if line.pump and line.done:
                x, z, turn = line.pump
                at = x, terrain.height(x, z), z
                found.append((things.shadow(ui, terrain, at, "pump"), None))
                found.append(element(models_yard.pump, (*at, 1., *yaw(turn))))
                lean = .32 * math.sin(3. * things.time) if any(agent.state == "work" and getattr(agent.item, "line", None) is line and line.busy for agent in town.agents) else -.25
                found.append(element(models_yard.pump_handle, (at[0], at[1] + models_yard.PIVOT, at[2], 1., *product(yaw(turn), pitch(lean)))))
        return found
