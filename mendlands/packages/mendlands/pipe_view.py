"""Drawing of the pipes, of their pumps and of the gutters of the sheets."""
from array import array
import math

from . import models_excavator, models_water, models_yard
from .basins import Basin
from .pipes import VALVES
from .place_view import TINT
from .rainwater import LIP
from .shapes import THING
from .turns import pitch, product, yaw

HIGH = .06                  # metres of the middle of a pipe above the ground
VALVE = {"open": models_yard.valve_open, "half": models_yard.valve_half, "closed": models_yard.valve_closed}
INSIDE = 2.7                # metres from the middle of a hollow to the end of a gutter


def along(terrain, line):
    """The 8 numbers of each metre of a line."""
    return metres((x, terrain.height(x, z) + HIGH, z) for x, z in line.steps())


def valve_at(line):
    """Metres from the source to the valve: after the pump when there is one, for both to be seen."""
    ways = [.2 * n for n in range(7, int(5 * line.long))]
    return next((away for away in ways if not line.pump or away > 1.4 and math.dist(line.at(away), line.pump[:2]) > .9 and math.dist(line.at(away - .4), line.pump[:2]) < math.dist(line.at(away), line.pump[:2])), .4 * line.long)


def fall(town, sheet):
    """The same for the gutter from a sheet to its water."""
    water = town.receiver(sheet.x, sheet.z, sheet.turn)
    if not water:
        return
    start, away = (*sheet.edge, sheet.floor(town.terrain) + LIP - .06), math.dist(sheet.edge, (water.x, water.z))
    part = 1 - (INSIDE if isinstance(water, Basin) else 0) / away
    end = start[0] + (water.x - start[0]) * part, start[1] + (water.z - start[1]) * part, town.pipes.top(water) + .02
    count = max(1, math.ceil(away * part))
    yield from metres(tuple(a + (b - a) * n / count for a, b in ((start[k], end[k]) for k in (0, 2, 1))) for n in range(count + 1))


def metres(points):
    points = list(points)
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
        sheets = town.yard.sheets
        state = pipes.changes, terrain.version, len(sheets)
        if self.shown != state:
            self.shown, self.kept = state, []
            laid, planned = [], []
            for line in pipes.lines:
                metres = list(along(terrain, line))
                done = len(metres) * line.done // line.pieces
                laid += metres[:done]
                planned += metres[done:]
            gutters = [metre for sheet in sheets for metre in fall(town, sheet)]
            wheels = {name: [] for name in VALVES}
            for line in pipes.lines:
                if line.done:
                    metres = valve_at(line)
                    (x, z), (u, w) = line.at(metres), line.at(metres + .1)
                    wheels[line.valve] += (x, terrain.height(x, z) + HIGH, z, 1., *yaw(math.atan2(u - x, w - z)))
            for name, wheel in wheels.items():
                if wheel:
                    self.kept.append(element(VALVE[name], wheel))
            for make, places, tint in ((models_yard.pipe, laid, 0), (models_yard.pipe, planned, TINT), (models_water.gutter, gutters, 0)):
                if places:
                    self.kept.append(element(make, [v for place in places for v in place], tint))
        found = list(self.kept)
        if len(points) > 1 and math.dist(*points[-2:]) > .1:
            found.append(element(models_yard.pipe, [v for metre in along(terrain, pipes.drawn(points)) for v in metre], TINT))
        for line in pipes.lines:
            if line.pump and line.done:
                x, z, turn = line.pump
                at = x, terrain.height(x, z), z
                if line is pipes.motored:
                    shake = .008 * math.sin(38. * things.time) if pipes.state(line) == "pipe_motor" else 0.
                    pump, _ = element(models_excavator.motor_pump, (at[0], at[1] + shake, at[2], 1., *yaw(turn)))
                    found += (things.shadow(ui, terrain, at, "motor_pump"), None), ({**pump, "pick": True}, ("machine", [2]))
                    continue
                found.append((things.shadow(ui, terrain, at, "pump"), None))
                found.append(element(models_yard.pump, (*at, 1., *yaw(turn))))
                lean = .32 * math.sin(3. * things.time) if any(agent.state == "work" and getattr(agent.item, "line", None) is line and line.busy for agent in town.agents) else -.25
                found.append(element(models_yard.pump_handle, (at[0], at[1] + models_yard.PIVOT, at[2], 1., *product(yaw(turn), pitch(lean)))))
        return found
