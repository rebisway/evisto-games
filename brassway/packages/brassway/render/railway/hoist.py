"""What moves with the goods lift above it: cables and their sheaves, winding wheel, chains and weights."""
import math
from array import array

from ...scenery.tower.sizes import TOP
from ...sim.level import COLORS
from ..geometry import BRASS, IRON, Builder

CABLES = (-1.95, 1.95)              # x of the cables hung to the side railings of the platform
CABLE_Z = 31.
HOOK = 1.1                          # height of the cable ends above the floor of the platform
SHEAVE = 0.24                       # radius
CABLE_TOP = TOP - 0.4               # axle of the sheaves, under their beam
PIECE = 0.5                         # length of cable drawn at once
# Lighter than the fixed brass: a turning part reflects less of the sky
GILT = "#FFE27A"

WHEEL = (0., TOP + 1.05, 27.75)     # in front of the frame, clear of its beams
RADIUS = 1.05                       # at which the chains leave the wheel
WEIGHTS = (-RADIUS, RADIUS)
HIGH, RATIO = 8.7, 0.5              # middle of a weight when the platform is down, and its fall per metre
TALL = 0.6                          # of a weight
LINK = 0.085


def weight_height(lift_height):
    return HIGH - RATIO * lift_height


def chain_links(lift_height):
    """Heights of the links from a weight to the wheel; those in excess are hidden in its rim."""
    low = weight_height(lift_height) + TALL / 2 + 0.06
    count = int((WHEEL[1] - weight_height(0.) + RATIO * 4.5) / LINK) + 1
    return [min(WHEEL[1], low + LINK * i) for i in range(count)]


def cable_pieces(lift_height):
    """Middles of the pieces of a cable; those in excess are gathered in the sheave."""
    low = lift_height + HOOK + PIECE / 2
    count = int((CABLE_TOP - HOOK) / PIECE) + 1
    return [min(CABLE_TOP - PIECE / 2, low + PIECE * i) for i in range(count)]


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _wheel(ui):
    b = Builder()
    b.ring((0, 0, 0), (0, 0, 1), 1.12, 0.13, 0, "", 40)
    b.ring((0, 0, -0.05), (0, 0, 1), 0.95, 0.06, 0, "", 40)
    b.wheel((0, 0, 0), (0, 0, 1), 0.92, 0, "", 8)
    b.cylinder((0, 0, -0.18), (0, 0, 1), 0.34, 0.18, 0, "", 16)
    b.cylinder((0, 0, -0.23), (0, 0, 1), 0.08, 0.08, 0, "", 12)
    return _mesh(ui, b)


def _sheave(ui):
    b = Builder()
    for z in (-0.06, 0.06):
        b.ring((0, 0, z), (0, 0, 1), SHEAVE, 0.045, 0, "", 24)
    b.wheel((0, 0, 0), (0, 0, 1), SHEAVE - 0.03, 0, "", 5)
    b.cylinder((0, 0, -0.11), (0, 0, 1), 0.22, 0.05, 0, "", 12)
    return _mesh(ui, b)


def _weight(ui):
    """A stack of cast iron slabs under their eye."""
    b = Builder()
    slab = TALL / 4
    for i in range(4):
        low = -TALL / 2 + slab * i
        b.chamfered((-0.17, low + 0.008, -0.12), (0.17, low + slab - 0.008, 0.12), 0, "", 0.03)
    b.ring((0, TALL / 2 + 0.05, 0), (0, 0, 1), 0.06, 0.02, 0, "", 12)
    return _mesh(ui, b)


def _link(ui, axis):
    b = Builder()
    b.ring((0, 0, 0), axis, 0.052, 0.016, 0, "", 8)
    return _mesh(ui, b)


def _piece(ui):
    b = Builder()
    b.rod((0, -PIECE / 2, 0), (0, PIECE / 2, 0), 0.022, 0, "", 8)
    return _mesh(ui, b)


def _data(places):
    data = array("f")
    for x, y, z in places:
        data.extend((x, y, z, 1, 0, 0, 0, 1))
    return data


class HoistView:
    def __init__(self, ui):
        self.ui = ui
        self.wheel, self.sheave, self.weight = _wheel(ui), _sheave(ui), _weight(ui)
        links = [_link(ui, (0, 0, 1)), _link(ui, (1, 0, 0))]
        piece = _piece(ui)
        self.chains = [(mesh, ui.copies_upload(_data(self._links(0., turned)))) for turned, mesh in enumerate(links)]
        self.cables = piece, ui.copies_upload(_data(self._cables(0.)))
        self.height = 0.

    def _links(self, height, turned):
        return [(x + side, y, WHEEL[2]) for x in WEIGHTS for side in (-0.07, 0.07)
                for y in chain_links(height)[turned::2]]

    def _cables(self, height):
        return [(x, y, CABLE_Z) for x in CABLES for y in cable_pieces(height)]

    def draws(self, lift, alpha):
        height = lift.at(alpha)
        if height != self.height:
            self.height = height
            for turned, (_, copies) in enumerate(self.chains):
                self.ui.copies_update(copies, _data(self._links(height, turned)))
            self.ui.copies_update(self.cables[1], _data(self._cables(height)))

        def part(mesh, color, material, **place):
            return {"mesh": mesh, "color": color, "params": (material, 0, 0, 0), **place}

        # Positive turns are clockwise seen from the front, as the weights go down on both sides
        yield part(self.wheel, GILT, BRASS, at=WHEEL, turn=(0, 0, RATIO * height / (math.tau * RADIUS)))
        for x in CABLES:
            yield part(self.sheave, COLORS["brass"], BRASS, at=(x, CABLE_TOP, CABLE_Z - SHEAVE),
                       turn=(0.25, 0, height / (math.tau * SHEAVE)))
        for x in WEIGHTS:
            yield part(self.weight, COLORS["iron"], IRON, at=(x, weight_height(height), WHEEL[2]))
        for mesh, copies in (*self.chains, self.cables):
            yield part(mesh, "#2A2E32", IRON, transforms=copies)
