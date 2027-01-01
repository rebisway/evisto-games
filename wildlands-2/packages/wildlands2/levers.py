"""The controls of a machine in reach, drawn on the view at both sides of it."""

import math

from .kits import WIDE, Bar, pictogram, plate
from .signs import ICONS

FIELD = 67                   # vertical angle of the view, in degrees
HALF = 34                    # half a control, in units of the canvas
# Drawing and side of each control. The sides of a machine come first, then the row under it.
SIGNS = {"Turn left": ("round left", "left"), "Turn right": ("round right", "right"), "Lower": ("minus", "left"), "Raise": ("plus", "right"),
         "Previous": ("left", "left"), "Next": ("right", "right"), "Smaller": ("minus", "left"), "Larger": ("plus", "right"),
         "Left": ("left", "left"), "Right": ("right", "right"), "Up": ("up", "above"), "Down": ("down", "below"),
         "Forward": ("up", "above"), "Erase": ("cross", "below"), "Closer": ("down", "below"), "Farther": ("up", "above"),
         "Earlier": ("left", "left"), "Later": ("right", "right"), "White light": ("sun", "left"), "Shadow light": ("moon", "right"),
         "Add water": ("drop plus", "left"), "Drain water": ("drop minus", "right"),
         "Swap the first two": ("swap left", "left"), "Swap the last two": ("swap right", "right"),
         "Copper": ("copper", "left"), "Iron": ("iron", "right"), "Empty it": ("cross", "below"),
         "Water": ("drop", "row"), "Sky": ("star", "row"), "Mine": ("crystal", "row"), "City": ("house", "row"), "Departure": ("rocket", "row"),
         "Clear tray": ("cross", "row"), "Low note": ("pitch 0", "row"), "Middle note": ("pitch 1", "row"), "High note": ("pitch 2", "row"),
         "Observe": ("eye", "row"), "Welcome": ("person", "row"), "Open the portal": ("opened", "row"), "Trade": ("page", "row")}


class Aim:
    """Whether the middle of the view is on a control: a click is then for it."""
    on = False


AIM = Aim()
METALS = {"copper": "#d08050", "iron": "#aebcc2"}


def handles(task):
    """Places of the controls of an objective."""
    if hasattr(task, "dials"):
        return [dial.cell for dial in task.dials]
    if hasattr(task, "slots"):
        return [slot[0] for slot in task.slots]
    if hasattr(task, "places") and callable(getattr(task, "cell", None)):
        return [task.cell(place) for place in task.places]
    for name in ("mirrors", "jobs", "corners") if not hasattr(task, "index") else ("mirrors", "jobs", "corners", "cells"):
        found = getattr(task, name, None)
        if found:
            return list(found.values()) if isinstance(found, dict) else list(found)
    return list(task.consoles()) or [getattr(task, name) for name in ("desk", "cell") if hasattr(task, name)]


def grip(task, position, reach=4.):
    """Place of the control in reach, or None when the player carries it."""
    if hasattr(task, "dark"):                # the lantern in hand
        return None
    places = [(math.hypot(cell[0]+.5-position[0], cell[2]+.5-position[2]), cell) for cell in handles(task)]
    away, cell = min(places, key=lambda entry: entry[0], default=(math.inf, None))
    return cell if away < reach else None


def project(point, eye, focus, height):
    """Place of a point of the world on the canvas, with the units of a block there, or None behind the eye."""
    ahead = [b-a for a, b in zip(eye, focus)]
    size = math.sqrt(sum(value*value for value in ahead)) or 1.
    fx, fy, fz = (value/size for value in ahead)
    flat = math.hypot(fx, fz) or 1e-6
    way = [a-b for a, b in zip(point, eye)]
    depth = way[0]*fx+way[1]*fy+way[2]*fz
    if depth < .25:
        return None
    side = (way[0]*fz-way[2]*fx)/flat
    rise = way[1]*flat-(way[0]*fx+way[2]*fz)*fy/flat
    scale = height/2/math.tan(math.radians(FIELD/2))/depth
    return WIDE/2+side*scale, height/2+rise*scale, scale


def sign(ui, name, x, y, color):
    """One drawing of SIGNS."""
    def tip(a, b, angle, size=11):
        ui.polygon([(a+size*math.cos(angle+turn), b+size*math.sin(angle+turn)) for turn in (0, 2.3, -2.3)], fill=color)

    if name.startswith("round"):
        way = -1 if name.endswith("left") else 1
        ui.polyline([(x+way*15*math.cos(angle), y-4+15*math.sin(angle)) for angle in (math.pi*(1.15-index*.095) for index in range(11))], color, 5)
        tip(x+way*15, y-9, -math.pi/2, 12)
    elif name in ("left", "right", "up", "down"):
        angle = {"left": math.pi, "right": 0., "up": math.pi/2, "down": -math.pi/2}[name]
        a, b = math.cos(angle), math.sin(angle)
        ui.segment((x-15*a, y-15*b), (x+4*a, y+4*b), color, 6)
        tip(x+7*a, y+7*b, angle, 13)
    elif name in ("minus", "plus"):
        ui.segment((x-13, y), (x+13, y), color, 6)
        if name == "plus":
            ui.segment((x, y-13), (x, y+13), color, 6)
    elif name == "cross":
        for way in (-1, 1):
            ui.segment((x-11, y-11*way), (x+11, y+11*way), color, 5)
    elif name.startswith("drop "):
        pictogram(ui, "drop", x-8, y, 34)
        ui.segment((x+9, y), (x+23, y), color, 5)
        if name.endswith("plus"):
            ui.segment((x+16, y-7), (x+16, y+7), color, 5)
    elif name.startswith("swap"):
        first = -1 if name.endswith("left") else 0
        for index in range(3):               # three lenses, two of them change places
            ui.circle((x+(index-1)*19, y-9), 7, fill=color if index-1 in (first, first+1) else "#4b6a76")
        middle = x+(first+.5)*19
        ui.segment((middle-9, y+11), (middle+9, y+11), color, 3)
        tip(middle-10, y+11, math.pi, 7)
        tip(middle+10, y+11, 0., 7)
    elif name in METALS:
        ui.polygon(((x-19, y-10), (x+19, y-10), (x+12, y+9), (x-12, y+9)), fill=METALS[name], color="#f3edda")
    elif name.startswith("pitch"):           # a ball on the lowest, middle or highest line
        for index in range(3):
            ui.segment((x-20, y+(index-1)*13), (x+20, y+(index-1)*13), "#4b6a76", 2)
        ui.circle((x, y+(int(name[-1])-1)*13), 9, fill=color)
    elif name in ICONS:
        pictogram(ui, name, x, y, 44)
    else:
        ui.label(name, (x, y), color, 1.5)


def places(labels, center):
    """Middle of each control, around a point of the canvas."""
    x, y, reach = center
    known = [SIGNS.get(label, (None, None))[1] for label in labels]
    if None in known or "row" in known or len(set(known)) < len(known):           # a row, for letters and notes
        return [(x+(index-(len(labels)-1)/2)*(2*HALF+12), y-reach*.55) for index in range(len(labels))]
    spots = {"left": (x-reach, y), "right": (x+reach, y), "above": (x, y+reach*.8), "below": (x, y-reach*.8)}
    return [spots[side] for side in known]


def draw(ui, place, eye, focus, height, title, labels, active, lit=(), clicked=False):
    """Draw the controls around the machine at `place`. Return the number of the one used, or None.

    `lit`: states of the switches. A click counts when the middle of the view is on a control.
    """
    seen = place and project((place[0]+.5, place[1]+1.1, place[2]+.5), eye, focus, height)
    if seen:
        reach = max(125, min(300, .85*seen[2]))
        center = (max(reach+60, min(WIDE-reach-60, seen[0])), max(reach*.8+95, min(height-reach*.8-60, seen[1])), reach)
    else:                                    # carried, or out of sight
        center = WIDE/2, 190., 125.
    used = None
    ui.begin_canvas((0, WIDE), (0, height), over=True, equal=False)
    for index, (label, (x, y)) in enumerate(zip(labels, places(labels, center))):
        aimed = abs(x-WIDE/2) < HALF and abs(y-height/2) < HALF
        AIM.on = AIM.on or aimed and active
        on = index < len(lit) and lit[index]
        plate(ui, x, y, HALF, HALF, "#f0bf62" if aimed or on else "#4b6a76", "#1d4a3ae8" if on else "#2b4952f0" if aimed else "#16272fd8", 4 if aimed or on else 2)
        sign(ui, SIGNS.get(label, (label,))[0], x, y-3, "#f3edda")
        ui.circle((x-HALF+4, y+HALF-4), 13, fill="#f0bf62")
        ui.label(str(index+1), (x-HALF+4, y+HALF-4), "#16272f", .9)
        if active and (ui.key(str(index+1)) or clicked and aimed):
            used = index
    if title:
        Bar.name(ui, title, center[0], max(20, center[1]-center[2]*.8-HALF-20))
    ui.end_canvas()
    return used
