"""The pieces of a building site on the view: their pictures, the one in hand, its outline and the rules."""

from array import array
import math

from . import settings
from .building import COLUMNS, HULL, LABELS, OBJECTS, ROOFS, STRIPS, WALL
from .i18n import translate
from .finale import CLOAK, CLOTH, cuboid
from .signs import BASE, ICONS
from .voxels import CLOTHING, CROP, FLUID, FRAME, GREEN
from .world import PLANK

PICTURES = "assets/images/pieces/"
WIDE = 1600                  # units of the canvas laid over the view
CELL, PITCH, LOW = 37, 84, 54
NAMED = 2.2                  # seconds the name of a piece stays after a change
LEARNT = 4                   # pieces after which the gestures are no longer recalled
RIGHT, WRONG = BASE+12, BASE+13  # green and red of item_models
INK = {"w": "#996338", "n": "#d8a66a", "s": "#8b9aa4", "p": "#e4ebe7", "o": "#d08050", "g": "#f0bf62", "k": "#3e454d",
       "e": "#58bd98", "c": "#52d0e8", "f": "#f08a42", "v": "#a995e0", "m": "#e6cc92"}
RULES = {"Airtight floor": "house", "Airlock": "door", "Air recycler": "wind", "Battery": "bolt", "Airtight crop beds": "leaf",
         "Glass roof": "roof", "Rich soil": "leaf", "Basin": "drop", "Planted shore": "leaf", "Spaced trees": "tree",
         "Species, three trees each": "flower", "Shelters close to flowers": "bee", "Flowers": "flower", "Clear square": "path",
         "Service posts": "crate", "Homes": "house", "Beds": "bed", "Corner beacons": "lit", "Pillars": "tower",
         "Covered rune": "roof", "Dam stones": "wall", "Closed river": "drop", "Firebricks around the hearth": "fire",
         "Opening": "opened", "Height of the tower": "tower", "Shelters with a roof and a way in": "house", "Plants": "leaf",
         "Species": "flower", "Platform": "path", "Socles reached": "socle", "Walls": "wall", "Roof": "roof",
         "Bed under the roof": "bed", "Sheltered bed": "bed", "Deck over the water, two blocks wide": "bridge", "Deep water": "wave",
         "Closed room": "house", "Bed": "bed", "Chest": "crate", "Crop beds": "leaf", "West dyke": "wall", "East dyke": "wall",
         "Rails": "train", "Supports": "tower", "Covered floor": "roof", "Entrance": "opened", "Rows of the bridge": "bridge",
         "Way to the south": "down", "Way to the east": "arrow"}


def picture(world, kind, look=None):
    """File of a piece, photographed in its world."""
    return f"{PICTURES}{world}_{kind}{f'_{look}' if look else ''}.png"


def world_of(session):
    return session.save_key.split("_")[1] if session.save_key else "builders"      # the tutorial is not saved


# Shape of the pieces.
def parts(kind, look=None):
    """A piece as (centre, extent, material) boxes of its world, its foot at the origin."""
    if kind == "plank":
        yield (0, .5, 0), (1, 1, 1), PLANK
    elif kind in COLUMNS:
        yield from (((0, level+.5, 0), (1, 1, 1), look or COLUMNS[kind]) for level in range(WALL))
    elif kind in ROOFS:
        yield from (((index-1.5, .5, 0), (1, 1, 1), look or ROOFS[kind]) for index in range(4))
    elif kind == "door":
        for way in (-1, 1):
            yield (way*.25, 1, 0), (.48, 2, .14), HULL
            yield (way*.08, 1, 0), (.05, 1.7, .17), GREEN
        yield (0, 2.5, 0), (1, 1, 1), look or HULL
    elif kind == "basin":
        yield (0, .2, 0), (2, .4, 2), FRAME
        yield (0, .42, 0), (1.7, .06, 1.7), FLUID
    elif kind in STRIPS:
        material = look or STRIPS[kind][0]
        yield from (((index-1.5, .2, 0), (1, .4, 1), material) for index in range(4))
        if kind == "tray":
            yield from (((index*.5-1.75, .62, z), (.12, .45, .12), CROP) for index in range(8) for z in (-.25, .25))
    elif kind == "bed":
        valley = look == PLANK
        yield (0, .5, 0), (1, 1, 1), look or OBJECTS[kind]
        yield (0, 1.03, .1), (.94, .1, .7), CLOAK if valley else CLOTHING
        yield (0, 1.1, -.36), (.8, .16, .24), CLOTH if valley else HULL
    elif OBJECTS.get(kind):
        yield (0, .5, 0), (1, 1, 1), look or OBJECTS[kind]


def hand(session):
    """Kind and material of the piece in hand, or None."""
    site = session.site() if hasattr(session, "site") else None
    return site and (site.piece, getattr(site, "looks", {}).get(site.piece))


def mesh(ui, session, kind, look):
    """Small copy of a piece, centred, with the size of a tool."""
    meshes = session.finale_meshes
    boxes = list(parts(kind, look))
    if not boxes:                            # plants and lamps
        return meshes.mesh(ui, kind), 1/{"fern": 3.4, "palm": 4.4, "bulb": 3.6}.get(kind, 1.)
    key = ("piece", kind, look)
    if key not in meshes.handles:
        tall = max(center[1]+extent[1]/2 for center, extent, _ in boxes)
        size = 1.5/max(tall, *(2*(abs(center[axis])+extent[axis]/2) for center, extent, _ in boxes for axis in (0, 2)))
        vertices = array("f")
        for center, extent, material in boxes:
            cuboid(vertices, (center[0]*size, (center[1]-tall/2)*size, center[2]*size), tuple(side*size for side in extent), material)
        meshes.handles[key] = ui.mesh_upload(vertices)
    return meshes.handles[key], 1.


def outline(ui, meshes, cells, right):
    """Draws of a piece about to be placed: green where it fits, red elsewhere."""
    low = [min(cell[axis] for cell in cells) for axis in range(3)]
    size = [max(cell[axis] for cell in cells)-low[axis]+1 for axis in range(3)]
    boxes = [(low, size)] if size[0]*size[1]*size[2] == len(set(cells)) else [(cell, (1, 1, 1)) for cell in cells]
    material, draws = RIGHT if right else WRONG, []
    for corner, extent in boxes:
        at = tuple(a+b/2 for a, b in zip(corner, extent))
        for name in ("edges", "fill"):
            key = ("outline", name, *extent, right)
            if key not in meshes.handles:
                vertices = array("f")
                if name == "fill":
                    cuboid(vertices, (0, 0, 0), tuple(side+.02 for side in extent), material)
                else:
                    for axis in range(3):
                        for a in (-1, 1):
                            for b in (-1, 1):
                                others = [side for index, side in enumerate(extent) if index != axis]
                                center, thick = [a*others[0]/2, b*others[1]/2], [.07, .07]
                                center.insert(axis, 0.)
                                thick.insert(axis, extent[axis]+.07)
                                cuboid(vertices, tuple(center), tuple(thick), material)
                meshes.handles[key] = ui.mesh_upload(vertices)
            draw = {"mesh": meshes.handles[key], "at": at, "shadow": False}
            draws.append({**draw, "blend": True, "color": "#ffffff4c"} if name == "fill" else draw)
    return draws


# Drawings on the view.
def pictogram(ui, name, x, y, size, back="#16272f"):
    """A drawing of the boards, on a canvas."""
    step = size/20
    for layer in ICONS[name].split(";"):
        ink, shape, *values = layer.split()
        color, values = INK.get(ink, back), [float(value) for value in values]
        if shape == "c":
            ui.circle((x+(values[0]-10)*step, y+(10-values[1])*step), values[2]*step, fill=color)
            continue
        thick = values.pop(0) if shape == "l" else 0
        points = [(x+(a-10)*step, y+(10-b)*step) for a, b in zip(values[::2], values[1::2])]
        if shape == "l":
            ui.polyline(points, color, max(1.5, thick*step))
        elif shape == "r":
            (a, b), (c, d) = points
            ui.polygon(((a, b), (c, b), (c, d), (a, d)), fill=color)
        else:
            ui.polygon(points, fill=color)


def plate(ui, x, y, wide, tall, edge="#345460", fill="#16272fd8", width=2):
    ui.polygon(((x-wide, y-tall), (x+wide, y-tall), (x+wide, y+tall), (x-wide, y+tall)), fill=fill, color=edge, width=width)


def mouse(ui, x, y, left):
    """A mouse with one of its buttons lit."""
    plate(ui, x, y, 11, 17, "#e4ebe7", "#3e454d")
    side = -5.5 if left else 5.5
    plate(ui, x+side, y+9, 5.5, 8, "#e4ebe7", "#f0bf62", 1)


class Bar:
    """The pieces at hand, at the bottom of the view."""

    def __init__(self):
        self.last, self.since, self.turned = None, -9., 0.

    def draw(self, ui, session, height, site, rules, stock, active):
        """Return the piece chosen in this frame, "plan" for the next piece of the plan, or None."""
        kit, chosen, count = site.kit, None, len(site.kit)
        helped = settings.guidance(session) != settings.EXPLORATION
        # The wheel goes round the pieces, the digits choose the first six.
        self.turned += ui.wheel() or 0 if active else 0
        if abs(self.turned) >= 1:
            chosen = kit[(kit.index(site.piece)-int(math.copysign(1, self.turned))) % count]
            self.turned = 0.
        for index, piece in enumerate(kit[:6]):
            if active and ui.key(str(index+1)):
                chosen = piece
        planned = bool(active and helped and getattr(site, "plan_of", True) and ui.key("n"))
        piece, clock = chosen or site.piece, ui.time()
        if (id(site), piece) != self.last:
            self.last, self.since = (id(site), piece), clock
        pitch = min(PITCH, 1480/count)
        cell = min(CELL, pitch/2-3)
        left = WIDE/2-(count-1)*pitch/2
        ui.begin_canvas((0, WIDE), (0, height), over=True, equal=False)
        for index, kind in enumerate(kit):
            x, here = left+index*pitch, kind == piece
            plate(ui, x, LOW, cell, cell, "#f0bf62" if here else "#4b6a76", "#2b4952ee" if here else "#16272fc8", 4 if here else 2)
            ui.sprite(picture(world_of(session), kind, getattr(site, "looks", {}).get(kind)), (x, LOW), width=cell*1.8, height=cell*1.8)
            if index < 6:
                ui.label(str(index+1), (x-cell+10, LOW+cell-12), "#f3edda", .85)
            if stock is not None:
                ui.label(str(stock), (x+cell-14, LOW-cell+11), "#f0bf62" if stock else "#ff7a66", .95)
        if clock-self.since < NAMED or count == 1:
            label = getattr(site, "labels", {}).get(piece, LABELS.get(piece, piece.capitalize()))
            self.name(ui, label, max(150, min(WIDE-150, left+kit.index(piece)*pitch)), LOW+cell+38)
        self.gestures(ui, site, left-cell-24, left+(count-1)*pitch+cell+24, helped and getattr(site, "plan_of", True))
        self.rules(ui, rules, height-38, helped)
        ui.end_canvas()
        return "plan" if planned else chosen

    @staticmethod
    def name(ui, text, x, y):
        half = 18+6.2*len(translate(text))
        plate(ui, x, y, half, 17, "#4b6a76")
        ui.label(text, (x, y), "#f3edda", 1.2)

    @staticmethod
    def gestures(ui, site, left, right, planned):
        """How to place and take back, until a few pieces stand. The plan stays at hand."""
        if len(site.pieces) < LEARNT:
            if left > 190:
                plate(ui, left-82, LOW, 78, 26)
                for shift, button, icon in ((-58, False, "down"), (18, True, "up")):
                    mouse(ui, left-82+shift, LOW, button)
                    pictogram(ui, "crate", left-82+shift+34, LOW-7, 22)
                    pictogram(ui, icon, left-82+shift+34, LOW+13, 15)
        if planned and right < 1500:
            plate(ui, right+40, LOW, 38, 26)
            ui.label("N", (right+20, LOW), "#f3edda", 1.)
            pictogram(ui, "page", right+54, LOW, 32)

    @staticmethod
    def rules(ui, rules, y, helped):
        """What the site still needs: each drawing turns green when its rule is met."""
        if not rules:
            return
        step = 132
        x = WIDE/2-(len(rules)-1)*step/2
        for index, (label, value, wanted) in enumerate(rules):
            met, at = value >= wanted, x+index*step
            plate(ui, at, y, 60, 24, "#7dd69a" if met else "#4b6a76", "#1d4a3ae0" if met else "#16272fd8")
            pictogram(ui, RULES.get(label, "check"), at-34, y, 34)
            if met:
                pictogram(ui, "check", at+20, y, 30)
            else:
                ui.label(f"{value}/{wanted}", (at+22, y), "#f3edda", 1.1)
        missing = next((label for label, value, wanted in rules if value < wanted), None)
        if missing and helped:
            Bar.name(ui, missing, WIDE/2, y-44)


BAR = Bar()
