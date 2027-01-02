"""The tipping skip, its chute and trough, drawn from the bodies of the physics, with the gantry of the hoist."""
from ..physics import tipper as physics
from ..sim.tipper import SKIP, TROUGH, X
from .geometry import BRASS, IRON, PAINT, Builder

WORLD = "brassway"
IRONWORK, GOLD, SHELL, STEEL = "#2B3034", "#C29A4B", "#3C5A57", "#B9BEC4"
GANTRY_X, TOP = X + 0.55, 2.35
BEADS = 14


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _plate(ui, size):
    b = Builder()
    w, h, d = (side / 2 for side in size)
    b.chamfered((-w, -h, -d), (w, h, d), 0, "", 0.012)
    return _mesh(ui, b)


def _frame(ui):
    """Posts of the skip, legs of the chute and the gantry over it all."""
    b = Builder()
    for dx in (-0.34, 0.34):
        b.rod((X + dx, 0., SKIP[2]), (X + dx, SKIP[1], SKIP[2]), 0.04, 0, "", 8)
        b.rod((X + dx, 0., 11.9), (X + dx, 0.66, 11.9), 0.025, 0, "", 8)
    b.rod((X - 0.36, SKIP[1], SKIP[2]), (X + 0.36, SKIP[1], SKIP[2]), 0.025, 0, "", 8)
    for z in (10.3, 13.15):
        b.rod((GANTRY_X, 0., z), (GANTRY_X, TOP, z), 0.05, 0, "", 10)
    b.rod((GANTRY_X, TOP, 10.3), (GANTRY_X, TOP, 13.15), 0.045, 0, "", 10)
    return _mesh(ui, b)


class TipperView:
    def __init__(self, ui):
        sizes = {name: size for name, (size, _) in
                 (*physics.SKIP_PARTS.items(), *physics.TROUGH_PARTS.items(), *physics.CHUTE_PARTS.items())}
        sizes["skip_flap"] = physics.FLAP[0]
        self.plates = {name: _plate(ui, size) for name, size in sizes.items()}
        self.frame = _frame(ui)
        self.ball = ui.mesh_shape("sphere", physics.BALL)
        self.bead = ui.mesh_shape("sphere", 0.018)

    def draws(self, tipper):
        yield {"mesh": self.frame, "color": IRONWORK, "params": (IRON, 0, 0, 0)}
        for name, mesh in self.plates.items():
            brass = name == "skip_flap"
            color = GOLD if brass else IRONWORK if name.startswith("chute") else SHELL
            yield {"mesh": mesh, "color": color, "params": (BRASS if brass else PAINT, 0, 0, 0),
                   "bodies": f"{WORLD}/{name}"}
        yield {"mesh": self.ball, "color": STEEL, "params": (BRASS, 0, 0, 0), "bodies": f"{WORLD}/{physics.GROUP}"}
        # The trough hangs from a carriage which runs along the gantry
        (x, y, z), _ = tipper.trough()
        middle = z + 0.35 if y <= TROUGH[1] + 0.01 else z + 0.2
        start, end = (GANTRY_X, TOP, middle), (x + 0.33, y, middle)
        for i in range(BEADS + 1):
            yield {"mesh": self.bead, "color": GOLD, "params": (BRASS, 0, 0, 0), "shadow": False,
                   "at": tuple(a + (b - a) * i / BEADS for a, b in zip(start, end))}
