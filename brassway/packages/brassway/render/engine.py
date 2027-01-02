"""The boiler with its gauge, the cylinder, the flywheel and its linkage, and the steam they let out."""
import math

from ..sim.boiler import SAFETY, WORKING
from .effects import Steam
from .geometry import BRASS, IRON, LAMP, PAINT, Builder

WORLD = "brassway"
BOILER_AT = (-5.95, 0., 27.75)      # foot of the upright boiler
# The linkage, in a plane beside the bed of the winch: the crank pin starts on top of the wheel
CENTRE = (-5.48, 0.78, 27.75)
WHEEL, CRANK, ROD, PISTON = 0.42, 0.16, 0.6, 0.3
PIN = (CENTRE[0] - 0.09, CENTRE[1] + CRANK, CENTRE[2])
PISTON_END = (PIN[0], CENTRE[1], CENTRE[2] - math.sqrt(ROD ** 2 - CRANK ** 2))
_LEAN = math.asin(CRANK / ROD)
ROD_TILT = (-math.sin(_LEAN / 2), 0., 0., math.cos(_LEAN / 2))
CYLINDER_Z = PISTON_END[2] - PISTON
DARK, GOLD, SHELL, FIRE, RED = "#2B3034", "#C29A4B", "#3C5A57", "#FF8A2A", "#C0321E"
CHIMNEY = (BOILER_AT[0], 2.75, BOILER_AT[2])
VALVE = (BOILER_AT[0] + 0.18, 1.95, BOILER_AT[2])
EXHAUST = (PIN[0], CENTRE[1] + 0.2, CYLINDER_Z - 0.1)
DIAL = (BOILER_AT[0], 1.35, BOILER_AT[2] - 0.4)


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _boiler(ui):
    b = Builder()
    profile = ((0, 0.), (0, 0.42), (0.12, 0.42), (0.14, 0.36), (1.55, 0.36), (1.7, 0.28), (1.82, 0.14), (1.85, 0.))
    b.lathe((0, 0, 0), (0, 1, 0), profile, 0, "", 24)
    b.disc((0, 2.25, 0), (0, 1, 0), 0.1, 0.95, 0, "", 14)                    # chimney
    b.disc((0, 2.72, 0), (0, 1, 0), 0.14, 0.06, 0, "", 14)
    b.rod((0.18, 1.7, 0.), (0.18, 1.92, 0.), 0.035, 0, "", 8)                    # safety valve
    b.rod((0.1, 1.1, 0.25), (0.4, 0.78, 0.15), 0.035, 0, "", 8)                  # steam pipe to the cylinder
    return _mesh(ui, b)


def _bands(ui):
    b = Builder()
    for y in (0.3, 0.95, 1.55):
        b.disc((0, y, 0), (0, 1, 0), 0.375, 0.05, 0, "", 24)
    b.disc((0, 1.35, -0.37), (0, 0, 1), 0.17, 0.04, 0, "", 24)              # rim of the gauge
    return _mesh(ui, b)


def _door(ui):
    b = Builder()
    b.chamfered((-0.14, 0.28, -0.39), (0.14, 0.52, -0.34), 0, "", 0.02)
    return _mesh(ui, b)


def _needle(ui):
    b = Builder()
    b.rod((0, -0.03, 0), (0, 0.12, 0), 0.01, 0, "", 6)
    b.ball((0, 0, 0), 0.022, 0, "", 8)
    return _mesh(ui, b)


def _cylinder(ui):
    b = Builder()
    z = CYLINDER_Z - CENTRE[2]
    b.disc((0, 0, z), (0, 0, 1), 0.11, 0.36, 0, "", 18)
    for end in (-0.18, 0.18):
        b.disc((0, 0, z + end), (0, 0, 1), 0.135, 0.04, 0, "", 18)
    b.chamfered((-0.07, -CENTRE[1], z - 0.1), (0.07, -0.1, z + 0.1), 0, "", 0.02)
    return _mesh(ui, b)


def _flywheel(ui):
    """Built upright, as the cylinder of its body: a rim, six spokes and the boss."""
    b = Builder()
    points = [(WHEEL * math.cos(math.tau * i / 24), WHEEL * math.sin(math.tau * i / 24)) for i in range(25)]
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        b.rod((x0, 0, z0), (x1, 0, z1), 0.04, 0, "", 8)
    for i in range(6):
        a = math.tau * i / 6
        b.rod((0, 0, 0), (WHEEL * math.cos(a), 0, WHEEL * math.sin(a)), 0.022, 0, "", 8)
    b.disc((0, 0, 0), (0, 1, 0), 0.08, 0.14, 0, "", 14)
    return _mesh(ui, b)


def _bar(ui, size):
    b = Builder()
    w, h, d = (s / 2 for s in size)
    b.chamfered((-w, -h, -d), (w, h, d), 0, "", 0.012)
    for z in (-d, d):
        b.disc((0, 0, z), (1, 0, 0), 0.035, size[0] * 1.6, 0, "", 10)
    return _mesh(ui, b)


class EngineView:
    def __init__(self, ui):
        self.boiler, self.bands, self.door = _boiler(ui), _bands(ui), _door(ui)
        self.needle, self.cylinder, self.flywheel = _needle(ui), _cylinder(ui), _flywheel(ui)
        self.rod, self.piston = _bar(ui, (0.04, 0.05, ROD)), _bar(ui, (0.06, 0.07, PISTON))
        self.face = ui.mesh_shape("sphere", 0.14)
        self.smoke, self.escape, self.exhaust = (Steam(ui, (at,) * 3, f"brassway.engine{i}")
                                                 for i, at in enumerate((CHIMNEY, VALVE, EXHAUST)))
        self.ui = ui

    def draws(self, lift):
        boiler = lift.winch.boiler

        def draw(mesh, color, material, at, turn=0.):
            return {"mesh": mesh, "color": color, "at": at, "turn": turn, "params": (material, 0, 0, 0)}

        yield draw(self.boiler, SHELL, PAINT, BOILER_AT)
        yield draw(self.bands, GOLD, BRASS, BOILER_AT)
        yield draw(self.door, FIRE if boiler.lit else DARK, LAMP if boiler.lit else IRON, BOILER_AT)
        # The needle sweeps three quarters of a turn; red once the engine can run
        turn = (0.375 - 0.75 * boiler.pressure / SAFETY) % 1.
        yield draw(self.needle, RED if boiler.pressure >= WORKING else DARK, PAINT, DIAL, (0., 0., turn))
        yield draw(self.cylinder, SHELL, PAINT, (PIN[0], CENTRE[1], CENTRE[2]))
        for mesh, color, material, group in ((self.flywheel, DARK, IRON, "flywheel"), (self.rod, GOLD, BRASS, "rod"),
                                             (self.piston, GOLD, BRASS, "piston")):
            yield {"mesh": mesh, "color": color, "params": (material, 0, 0, 0), "bodies": f"{WORLD}/{group}"}
        if boiler.lit:
            yield from self.smoke.draws(self.ui)
        if boiler.blowing:
            yield from self.escape.draws(self.ui)
        if boiler.required and boiler.running and lift.winch.complete:
            yield from self.exhaust.draws(self.ui)
