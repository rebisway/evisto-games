"""The winch by the lift: its bed and motor, then the parts fitted on it. The drum turns with the platform."""
import math

from ..sim.winch import DRUM
from .geometry import BRASS, IRON, PAINT, PLANKS, Builder

# Centre of the bed on the ground
X, Z = -4.5, 27.75
WORLD = "brassway"          # the physics world of the district
DARK, GOLD, WOOD, ROPE, MOTOR = "#2B3034", "#C29A4B", "#5A4030", "#B8A57E", "#2F6360"
AXIS = 0.62                 # height of the shafts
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


def _motor(ui):
    b = Builder()
    b.cylinder((-0.62, AXIS, 0.), (1, 0, 0), 0.24, 0.46, 0, "", 20)
    for x in (-0.8, -0.62, -0.44):
        b.cylinder((x, AXIS, 0.), (1, 0, 0), 0.265, 0.05, 0, "", 20)
    b.chamfered((-0.8, 0.3, -0.18), (-0.44, 0.44, 0.18), 0, "", 0.02)
    b.rod((-0.4, AXIS, 0.), (-0.3, AXIS, 0.), 0.04, 0, "", 10)
    return _mesh(ui, b)


def _coupling(ui):
    b = Builder()
    for x in (-0.31, -0.23):
        b.cylinder((x, AXIS, 0.), (1, 0, 0), 0.1, 0.06, 0, "", 16)
    b.rod((-0.23, AXIS, 0.), (-0.1, AXIS, 0.), 0.04, 0, "", 10)
    return _mesh(ui, b)


def _gear(ui, radius):
    """A cog about the x axis, centred on the origin."""
    b = Builder()
    b.cylinder((0, 0, 0), (1, 0, 0), radius * 0.86, 0.08, 0, "", 28)
    b.cylinder((0, 0, 0), (1, 0, 0), radius * 0.25, 0.14, 0, "", 12)
    teeth = max(8, int(radius * 80))
    for i in range(teeth):
        a = math.tau * i / teeth
        b.rod((-0.035, radius * 0.82 * math.cos(a), radius * 0.82 * math.sin(a)),
              (-0.035, radius * math.cos(a), radius * math.sin(a)), 0.022, 0, "", 6)
        b.rod((0.035, radius * 0.82 * math.cos(a), radius * 0.82 * math.sin(a)),
              (0.035, radius * math.cos(a), radius * math.sin(a)), 0.022, 0, "", 6)
    return _mesh(ui, b)


def _drum(ui):
    b = Builder()
    b.cylinder((0, 0, 0), (0, 1, 0), DRUM * 0.8, 0.44, 0, "", 24)
    for y in (-0.24, 0.24):
        b.cylinder((0, y, 0), (0, 1, 0), DRUM * 1.15, 0.04, 0, "", 24)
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
    b.cylinder((0.54, 2.34, 0.), (1, 0, 0), 0.13, 0.06 + 0.12 * (falls - 1), 0, "", 20)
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
        self.bed, self.motor, self.coupling = _bed(ui), _motor(ui), _coupling(ui)
        self.drum, self.brake = _drum(ui), _brake(ui)
        self.cables = {falls: _cable(ui, falls) for falls in (1, 2)}
        self.ui, self.gears = ui, {}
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
        yield draw(self.motor, MOTOR, PAINT)
        yield {"mesh": self.ballast, "color": DARK, "params": (IRON, 0, 0, 0), "bodies": f"{WORLD}/{BALLAST}"}
        if "coupling" in winch.fitted:
            yield draw(self.coupling, DARK, IRON)
        if "reducer" in winch.fitted:
            # Two wheels whose sizes show the ratio: the higher it is, the smaller the driver
            driver = 0.25 / (1 + winch.ratio ** 0.5 / 2)
            for radius, height, way in ((driver, AXIS, winch.ratio), (0.34 - driver, AXIS, -1)):
                key = round(radius, 3)
                if key not in self.gears:
                    self.gears[key] = _gear(self.ui, radius)
                z = 0. if way > 0 else -0.34
                yield draw(self.gears[key], GOLD, BRASS, (-0.08, height, z), (0, spin * way % 1, 0))
        if "cable" in winch.fitted:
            yield {"mesh": self.drum, "color": DARK, "params": (IRON, 0, 0, 0), "bodies": f"{WORLD}/drum"}
            yield draw(self.cables[winch.falls], ROPE, PAINT)
            yield from self.rope()
        if "brake" in winch.fitted:
            yield draw(self.brake, "#8E2F22", PAINT)
