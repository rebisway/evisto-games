"""The building site, the placed parts and the ghost with its sockets."""
import math

from ..sim.build.assembly import SITE
from ..sim.build.parts import PARTS
from .geometry import BRASS, IRON, PAINT, PLANKS, Builder
from .railway import parts as shapes

WOOD, DARK, GOLD = "#8A5A34", "#2B3034", "#C29A4B"
FITS, REFUSED, SOCKET = "#6FD07A90", "#E0503C90", "#FFD76A"


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _chassis(ui):
    """Two side beams and cross bars resting on two trestles."""
    b = Builder()
    for x in (-0.28, 0.28):
        b.chamfered((x - 0.05, 0.26, -0.8), (x + 0.05, 0.38, 0.8), 0, "", 0.018)
    for z in (-0.74, 0., 0.74):
        b.rod((-0.3, 0.32, z), (0.3, 0.32, z), 0.032, 0, "", 10)
    for z in (-0.73, 0.73):
        b.chamfered((-0.42, 0.18, z - 0.06), (0.42, 0.26, z + 0.06), 0, "", 0.02)
        for x in (-0.36, 0.36):
            b.rod((x, 0., z), (x * 0.8, 0.2, z), 0.035, 0, "", 8)
    return _mesh(ui, b)


def _axle(ui):
    b = Builder()
    b.rod((-0.46, 0.17, 0), (0.46, 0.17, 0), 0.028, 0, "", 12)
    for side in (-1, 1):
        profile = ((0, 0.), (0, 0.17), (0.02, 0.17), (0.03, 0.15), (0.08, 0.145), (0.06, 0.12), (0.06, 0.06),
                   (0.11, 0.045), (0.12, 0.))
        b.lathe((side * 0.34, 0.17, 0), (side, 0, 0), profile, 0, "", 24)
        b.chamfered((side * 0.28 - 0.06, 0.16, -0.06), (side * 0.28 + 0.06, 0.27, 0.06), 0, "", 0.02)
    return _mesh(ui, b)


def _beam(ui):
    b = Builder()
    b.chamfered((-0.65, 0., -0.06), (0.65, 0.08, 0.06), 0, "", 0.022)
    for x in (-0.6, -0.28, 0.28, 0.6):
        b.ball((x, 0.08, 0), 0.02, 0, "", 8)
    return _mesh(ui, b)


def _rod(ui):
    """A gauge rod with its sliding marks."""
    b = Builder()
    b.lathe((0, 0, 0), (0, 1, 0), ((0, 0.045), (0.04, 0.03), (0.06, 0.014), (0.86, 0.014), (0.9, 0.)), 0, "", 12)
    for y in (0.25, 0.45, 0.65, 0.85):
        b.cylinder((0, y, 0), (0, 1, 0), 0.015, 0.03, 0, "", 12)
    return _mesh(ui, b)


MESHES = {"chassis": (_chassis, WOOD, PLANKS), "axle": (_axle, DARK, IRON), "beam": (_beam, WOOD, PLANKS),
          "rod": (_rod, GOLD, BRASS)}


class BuildView:
    def __init__(self, ui):
        self.parts = {name: (make(ui), color, material) for name, (make, color, material) in MESHES.items()}
        self.ball = shapes.block(ui, 0.08, 0.08, 0.08, 0.03)
        # Painted lines around the site, flush with the paving
        x0, x1, z0, z1 = SITE
        b = Builder()
        for x, z, wide, deep in (((x0 + x1) / 2, z0, x1 - x0, 0.06), ((x0 + x1) / 2, z1, x1 - x0, 0.06),
                                 (x0, (z0 + z1) / 2, 0.06, z1 - z0), (x1, (z0 + z1) / 2, 0.06, z1 - z0)):
            b.box((x - wide / 2, 0., z - deep / 2), (x + wide / 2, 0.008, z + deep / 2), 0, "", skip=("bottom",))
        self.lines = _mesh(ui, b)

    def draws(self, assembly, ghost):
        yield {"mesh": self.lines, "color": "#E0AC2A", "params": (PAINT, 0, 0, 0), "shadow": False}
        for instance in assembly.instances.values():
            mesh, color, material = self.parts[instance.part]
            x, y, z, quarters = instance.pose
            yield {"mesh": mesh, "color": color, "at": (x, y, z), "turn": quarters / 4,
                   "params": (material, 0, 0, 0)}
        if not ghost:
            return
        x, y, z, quarters = ghost.pose
        yield {"mesh": self.parts[ghost.part][0], "color": REFUSED if ghost.reason else FITS, "at": (x, y, z),
               "turn": quarters / 4, "params": (PAINT, 0, 0, 0), "blend": True, "shadow": False}
        kind = PARTS[ghost.part].accepts
        for _, _, at in assembly.free_sockets(kind) if kind else ():
            yield {"mesh": self.ball, "color": SOCKET, "at": at, "turn": math.pi / 4 / math.tau,
                   "params": (PAINT, 0, 0, 0), "shadow": False}
