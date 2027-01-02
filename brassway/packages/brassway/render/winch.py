"""The winch by the lift: its bed and motor, then the parts fitted on it. The drum turns with the platform."""
import math

from ..sim.winch import DRUM
from . import gears
from .gears import CENTRES, TRAINS, module, phases
from .geometry import BRASS, IRON, PAINT, PLANKS, Builder

# Centre of the bed on the ground
X, Z = -4.5, 27.75
WORLD = "brassway"          # the physics world of the district
DARK, GOLD, WOOD, ROPE, MOTOR = "#2B3034", "#C29A4B", "#5A4030", "#B8A57E", "#2F6360"
AXIS = 0.78                 # height of the shafts
FIRST, SECOND = -0.05, 0.11     # planes of the two stages of the reducer
# Bodies moved by the physics (physics/winch.py)
DRUM_AT = (X + 0.54, AXIS, Z)
HANG = (X + 0.86, 2.34, Z - 0.75)           # where the cable leaves the boom
BALLAST, BALLAST_SIZE = "ballast", (0.34, 0.42, 0.34)
BEADS = 24                                  # of the hanging cable


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _bed(ui):
    b = Builder()
    b.chamfered((-0.95, 0.18, -0.55), (0.95, 0.3, 0.55), 0, "", 0.03)
    for x in (-0.8, 0.8):
        b.chamfered((x - 0.09, 0., -0.5), (x + 0.09, 0.18, 0.5), 0, "", 0.02)
    for x in (-0.28, 0.22, 0.86):       # bearing posts
        b.chamfered((x - 0.05, 0.3, -0.1), (x + 0.05, AXIS, 0.1), 0, "", 0.02)
    return _mesh(ui, b)


def _shaft(ui):
    """From the flywheel of the engine to the coupling."""
    b = Builder()
    b.rod((-0.98, AXIS, 0.), (-0.3, AXIS, 0.), 0.04, 0, "", 10)
    b.chamfered((-0.62, 0.3, -0.12), (-0.48, AXIS + 0.06, 0.12), 0, "", 0.02)
    return _mesh(ui, b)


def _coupling(ui):
    b = Builder()
    for x in (-0.31, -0.23):
        b.disc((x, AXIS, 0.), (1, 0, 0), 0.1, 0.06, 0, "", 16)
    b.rod((-0.23, AXIS, 0.), (FIRST, AXIS, 0.), 0.04, 0, "", 10)
    return _mesh(ui, b)


def _arbors(ui):
    """The layshaft on its two posts and the shaft from the last wheel to the drum."""
    b = Builder()
    b.rod((-0.16, AXIS, -CENTRES), (0.22, AXIS, -CENTRES), 0.025, 0, "", 10)
    for x in (-0.13, 0.19):
        b.chamfered((x - 0.025, 0.3, -CENTRES - 0.06), (x + 0.025, AXIS, -CENTRES + 0.06), 0, "", 0.01)
    b.rod((FIRST, AXIS, 0.), (0.32, AXIS, 0.), 0.03, 0, "", 10)
    return _mesh(ui, b)


def _train(ui, ratio):
    """The four gears of `ratio`: mesh, place, turns for one turn of the drum."""
    first, second = TRAINS[ratio]
    m, n = module(first), module(second)
    # The shaft line stands at +z of the layshaft: angles of the outlines run from y to z
    a, c = phases(first, -math.pi / 2), phases(second, math.pi / 2)
    half = second[1] / second[0]
    return [(gears.mesh(ui, first[0], m, a[0]), (FIRST, AXIS, 0.), ratio),
            (gears.mesh(ui, first[1], m, a[1]), (FIRST, AXIS, -CENTRES), -half),
            (gears.mesh(ui, second[0], n, c[0]), (SECOND, AXIS, -CENTRES), -half),
            (gears.mesh(ui, second[1], n, c[1]), (SECOND, AXIS, 0.), 1)]


def _drum(ui):
    b = Builder()
    b.disc((0, 0, 0), (0, 1, 0), DRUM * 0.8, 0.44, 0, "", 24)
    for y in (-0.24, 0.24):
        b.disc((0, y, 0), (0, 1, 0), DRUM * 1.15, 0.04, 0, "", 24)
    for i in range(6):                  # ribs which show that it turns
        a = math.tau * i / 6
        b.rod((DRUM * 0.8 * math.cos(a), -0.22, DRUM * 0.8 * math.sin(a)),
              (DRUM * 0.8 * math.cos(a), 0.22, DRUM * 0.8 * math.sin(a)), 0.012, 0, "", 6)
    return _mesh(ui, b)


def _cable(ui, falls):
    b = Builder()
    for i in range(falls):
        x = 0.54 + 0.12 * (i - (falls - 1) / 2)
        b.rod((x, AXIS + DRUM * 0.8, 0.), (x, 2.3, 0.), 0.018, 0, "", 8)
    b.disc((0.54, 2.34, 0.), (1, 0, 0), 0.13, 0.06 + 0.12 * (falls - 1), 0, "", 20)
    b.rod((0.86, 0.3, -0.3), (0.86, 2.34, -0.3), 0.04, 0, "", 8)       # the gallows of the pulley
    b.rod((0.86, 2.34, -0.3), (0.4, 2.34, 0.), 0.035, 0, "", 8)
    b.rod((0.86, 2.34, -0.3), (0.86, 2.34, -0.75), 0.035, 0, "", 8)    # the boom of the counterweight
    return _mesh(ui, b)


def _ballast(ui):
    b = Builder()
    w, h, d = (side / 2 for side in BALLAST_SIZE)
    b.chamfered((-w, -h, -d), (w, h, d), 0, "", 0.04)
    for y in (-h * 0.55, h * 0.55):         # iron straps
        b.chamfered((-w - 0.012, y - 0.025, -d - 0.012), (w + 0.012, y + 0.025, d + 0.012), 0, "", 0.01)
    return _mesh(ui, b)


def _brake(ui):
    b = Builder()
    b.chamfered((0.34, AXIS + 0.22, -0.16), (0.46, AXIS + 0.34, 0.16), 0, "", 0.03)
    b.rod((0.4, AXIS + 0.3, 0.14), (0.4, 0.34, 0.44), 0.025, 0, "", 8)
    b.ball((0.4, AXIS + 0.34, 0.14), 0.05, 0, "", 10)
    return _mesh(ui, b)


class WinchView:
    def __init__(self, ui):
        self.bed, self.shaft, self.coupling = _bed(ui), _shaft(ui), _coupling(ui)
        self.drum, self.brake = _drum(ui), _brake(ui)
        self.cables = {falls: _cable(ui, falls) for falls in (1, 2)}
        self.arbors = _arbors(ui)
        self.ui, self.trains = ui, {}
        self.ballast, self.bead = _ballast(ui), ui.mesh_shape("sphere", 0.022)

    def rope(self):
        """Beads from the boom to wherever the physics has the ballast."""
        body = self.ui.physics_body(WORLD, BALLAST)
        if not body or len(body["at"]) != 3:
            return
        x, y, z = body["at"]
        end = x, y + BALLAST_SIZE[1] / 2, z
        for i in range(BEADS + 1):
            yield {"mesh": self.bead, "color": ROPE, "params": (PAINT, 0, 0, 0), "shadow": False,
                   "at": tuple(a + (b - a) * i / BEADS for a, b in zip(HANG, end))}

    def draws(self, lift, alpha=1.):
        winch = lift.winch

        def draw(mesh, color, material, at=(0., 0., 0.), turn=0.):
            return {"mesh": mesh, "color": color, "at": (X + at[0], at[1], Z + at[2]), "turn": turn,
                    "params": (material, 0, 0, 0)}

        spin = lift.at(alpha) / (math.tau * DRUM) * winch.falls      # turns of the drum
        yield draw(self.bed, WOOD, PLANKS)
        yield draw(self.shaft, DARK, IRON)
        yield {"mesh": self.ballast, "color": DARK, "params": (IRON, 0, 0, 0), "bodies": f"{WORLD}/{BALLAST}"}
        if "coupling" in winch.fitted:
            yield draw(self.coupling, DARK, IRON)
        if "reducer" in winch.fitted:
            if winch.ratio not in self.trains:
                self.trains[winch.ratio] = _train(self.ui, winch.ratio)
            yield draw(self.arbors, DARK, IRON)
            # The train turns with the engine, slower at each stage
            last = winch.shaft / (math.tau * winch.ratio)
            for gear, at, turns in self.trains[winch.ratio]:
                yield draw(gear, GOLD, BRASS, at, (0, last * turns % 1, 0))
        if "cable" in winch.fitted:
            yield {"mesh": self.drum, "color": DARK, "params": (IRON, 0, 0, 0), "bodies": f"{WORLD}/drum"}
            yield draw(self.cables[winch.falls], ROPE, PAINT)
            yield from self.rope()
        if "brake" in winch.fitted:
            yield draw(self.brake, "#8E2F22", PAINT)
