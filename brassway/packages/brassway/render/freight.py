"""Chock, nacelle and its cradle, buffer area with its lamp, hand cart and crate."""
import math

from ..physics.cart import AXLES, BODY, CART, CRATE, RADIUS, SIDE, WHEELS
from ..sim.freight import BUFFER, STAND
from .geometry import BRASS, CANVAS, IRON, LAMP, PAINT, PLANKS, Builder

WORLD = "brassway"
WOOD, DARK, GOLD, SKIN = "#6A4830", "#2B3034", "#C29A4B", "#B9A27A"
GREEN, RED, YELLOW = "#5FE07A", "#E8503C", "#E0AC2A"


def _mesh(ui, b):
    return ui.mesh_upload(b.batches[0, "", ""])


def _chock(ui):
    b = Builder()
    b.chamfered((-0.22, 0., -0.08), (0.22, 0.09, 0.08), 0, "", 0.04)
    b.rod((0., 0.08, 0.), (0., 0.3, -0.06), 0.02, 0, "", 8)
    b.ball((0., 0.31, -0.065), 0.035, 0, "", 8)
    return _mesh(ui, b)


def _nacelle(ui):
    """A small closed hull with its brass ribs, its origin under it."""
    b = Builder()
    profile = ((0, 0.), (0.04, 0.14), (0.16, 0.23), (0.35, 0.26), (0.54, 0.23), (0.66, 0.14), (0.7, 0.))
    b.lathe((0, 0.27, -0.35), (0, 0, 1), profile, 0, "", 20)
    return _mesh(ui, b)


def _ribs(ui):
    b = Builder()
    for z, radius in ((-0.2, 0.25), (0., 0.275), (0.2, 0.25)):
        b.disc((0, 0.27, z), (0, 0, 1), radius, 0.035, 0, "", 20)
    return _mesh(ui, b)


def _cradles(ui):
    b = Builder()
    for z in (-0.22, 0.22):
        b.chamfered((-0.32, 0., z - 0.06), (0.32, 0.07, z + 0.06), 0, "", 0.02)
        for x in (-0.2, 0.2):
            b.chamfered((x - 0.06, 0.07, z - 0.05), (x + 0.06, 0.17, z + 0.05), 0, "", 0.02)
    return _mesh(ui, b)


def _straps(ui):
    b = Builder()
    for z in (-0.12, 0.12):
        b.disc((0, 0.27, z), (0, 0, 1), 0.3, 0.07, 0, "", 20)
    return _mesh(ui, b)


def _area(ui):
    b = Builder()
    x0, x1, z0, z1 = BUFFER
    for z in (z0, z1):
        b.box((x0, 0., z - 0.03), (x1, 0.008, z + 0.03), 0, "", skip=("bottom",))
    for x in (x0, x1):
        b.box((x - 0.03, 0., z0), (x + 0.03, 0.008, z1), 0, "", skip=("bottom",))
    return _mesh(ui, b)


def _post(ui):
    b = Builder()
    b.rod((0, 0, 0), (0, 1.15, 0), 0.035, 0, "", 10)
    b.chamfered((-0.09, 0., -0.09), (0.09, 0.06, 0.09), 0, "", 0.02)
    return _mesh(ui, b)


def _cart(ui):
    """The deck of the cart with its handle, about the centre of its body."""
    b = Builder()
    w, h, d = (s / 2 for s in BODY)
    b.chamfered((-w, -h, -d), (w, h, d), 0, "", 0.035)
    for x in (-0.28, 0.28):
        b.rod((x, 0., -d), (x, 0.55, -d - 0.25), 0.022, 0, "", 8)
    b.rod((-0.28, 0.55, -d - 0.25), (0.28, 0.55, -d - 0.25), 0.028, 0, "", 8)
    return _mesh(ui, b)


def _crate(ui):
    b = Builder()
    h = SIDE / 2
    b.chamfered((-h, -h, -h), (h, h, h), 0, "", 0.035)
    for y in (-h * 0.6, h * 0.6):
        b.chamfered((-h - 0.012, y - 0.02, -h - 0.012), (h + 0.012, y + 0.02, h + 0.012), 0, "", 0.008)
    return _mesh(ui, b)


HANGAR = (-9.5, 7.95, 38.)       # on the roof of the high shed


class FreightView:
    def __init__(self, ui):
        self.chock, self.nacelle, self.ribs = _chock(ui), _nacelle(ui), _ribs(ui)
        self.cradles, self.straps, self.area, self.post = _cradles(ui), _straps(ui), _area(ui), _post(ui)
        self.cart, self.crate = _cart(ui), _crate(ui)
        self.wheel = ui.mesh_shape("cylinder", RADIUS, 0.08)
        self.lamp = ui.mesh_shape("sphere", 0.08)

    def draws(self, freight, rail, alpha=1.):
        def draw(mesh, color, material, at=(0., 0., 0.), turn=0.):
            return {"mesh": mesh, "color": color, "at": at, "turn": turn, "params": (material, 0, 0, 0)}

        yaw = rail.pose(alpha)[1] / 6.283185307
        # Chock: under the rear wheels when set, hung on the buffer beam otherwise
        yield draw(self.chock, YELLOW, PAINT, rail.to_world((0.3, 0.02, -0.99) if freight.chocked
                                                            else (-0.38, 0.42, -0.98), alpha), yaw)
        yield draw(self.cradles, WOOD, PLANKS, (STAND[0], 0., STAND[1]))
        # The nacelle swings from where it was to where it goes, and stays on the hangar once delivered
        def place(name):
            if name == "stand":
                return (STAND[0], 0.13, STAND[1]), 0.
            if name == "wagon":
                return rail.to_world((0., 0.6, 0.47), alpha), yaw
            return HANGAR, 0.

        at, turn = place(freight.nacelle)
        if freight.travel < 1.:
            start, before = place(freight.origin)
            t = freight.travel * freight.travel * (3. - 2. * freight.travel)
            arc = math.sin(math.pi * t) * (3.5 if freight.nacelle == "hangar" else 0.8)
            at = tuple(p + (q - p) * t + (arc if i == 1 else 0.) for i, (p, q) in enumerate(zip(start, at)))
            turn = before + (turn - before) * t
        yield draw(self.nacelle, SKIN, CANVAS, at, turn)
        yield draw(self.ribs, GOLD, BRASS, at, turn)
        if freight.strapped:
            yield draw(self.straps, DARK, IRON, at, turn)
        x0, x1, z0, z1 = BUFFER
        yield {"mesh": self.area, "color": YELLOW, "params": (PAINT, 0, 0, 0), "shadow": False}
        yield draw(self.post, DARK, IRON, (x0 - 0.2, 0., z1))
        yield draw(self.lamp, RED if freight.received else GREEN, LAMP, (x0 - 0.2, 1.22, z1))
        for mesh, color, material, group in ((self.cart, DARK, IRON, CART), (self.crate, WOOD, PLANKS, CRATE),
                                             (self.wheel, GOLD, BRASS, WHEELS)):
            yield {"mesh": mesh, "color": color, "params": (material, 0, 0, 0), "bodies": f"{WORLD}/{group}"}
