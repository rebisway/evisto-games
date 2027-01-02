"""Rails, switch lever, buffers and wagon as draws of scene3d. Reads the yard and never changes it."""
import math
from array import array

from .aim import BRAKE_AT, CALLS, CONTROLS, LEVER, STEP_BOXES
from .level import COLORS
from .lift import Lift
from .rail import LENGTH, WHEELBASE, WIDTH
from .world import platform

GAUGE = 0.8                 # between the two rails
RAIL, SLEEPER = 0.5, 0.65   # spacing of rail pieces and of sleepers, in metres
BAR = 0.08                  # thickness of the bars of gates and railings
BLADES = 3.2                # length of rail showing which way the switch is set
LEAN = 0.09                 # turns of the lever away from upright
LIT = "#FFF0B8"             # tint of the aimed thing
GLOW = 0.45                 # share of the tint, low enough to keep the relief of the part
STEEL, TIMBER = "#2B3034", "#5E4A36"


def lit(color):
    """`color` tinted to show that it is aimed at."""
    mixed = (round(int(color[i:i + 2], 16) * (1 - GLOW) + int(LIT[i:i + 2], 16) * GLOW) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(mixed)


def pieces(edge, step, start=0., end=None):
    """(position, heading, length) of the pieces covering an edge from `start` to `end`."""
    end = edge.length if end is None else end
    count = max(1, round((end - start) / step))
    length = (end - start) / count
    for i in range(count):
        yield *edge.pose(start + length * (i + 0.5)), length


def copies(ui, places):
    """Kept copies from (x, y, z, heading)."""
    data = array("f")
    for x, y, z, yaw in places:
        data.extend((x, y, z, 1, 0, math.sin(yaw / 2), 0, math.cos(yaw / 2)))
    return ui.copies_upload(data)


def shifted(position, yaw, side, up, ahead=0.):
    """A point in the frame of something at `position` heading `yaw`."""
    x, y, z = position
    sin, cos = math.sin(yaw), math.cos(yaw)
    return x + side * cos + ahead * sin, y + up, z - side * sin + ahead * cos


class RailView:
    def __init__(self, ui, track):
        self.track = track
        rail = ui.mesh_shape("box", 0.07, 0.07, RAIL + 0.04)
        sleeper = ui.mesh_shape("box", 1.15, 0.03, 0.16)
        blade = ui.mesh_shape("box", 0.09, 0.08, RAIL + 0.04)
        steel, timber = [], []
        for edge in track.edges.values():
            if edge.id == "deck":           # drawn with the platform, which moves
                continue
            for position, yaw, _ in pieces(edge, RAIL):
                steel += [(*shifted(position, yaw, side, 0.05), yaw) for side in (-GAUGE / 2, GAUGE / 2)]
            timber += [(*shifted(position, yaw, 0, 0.018), yaw) for position, yaw, _ in pieces(edge, SLEEPER)]
        self.static = [{"mesh": rail, "color": STEEL, "transforms": copies(ui, steel)},
                       {"mesh": sleeper, "color": TIMBER, "transforms": copies(ui, timber)}]

        # Buffers: a timber beam across the end of the rails
        beam = ui.mesh_shape("box", 1.1, 0.16, 0.14)
        stop = ui.mesh_shape("box", 0.12, 0.3, 0.16)
        for edge, s in track.dead_ends():
            position, yaw = edge.pose(s)
            self.static.append({"mesh": beam, "color": COLORS["brick"], "at": shifted(position, yaw, 0, 0.32),
                                "turn": yaw / math.tau})
            for side in (-GAUGE / 2, GAUGE / 2):
                self.static.append({"mesh": stop, "color": COLORS["iron"], "at": shifted(position, yaw, side, 0.15),
                                    "turn": yaw / math.tau})

        self.blades = {}        # (node, setting) -> draw
        for node, (_, branches) in track.switches.items():
            for setting, branch in branches.items():
                edge = track.edges[branch]
                span = (0., BLADES) if edge.start == node else (edge.length - BLADES, edge.length)
                places = [(*shifted(p, yaw, side, 0.065), yaw) for p, yaw, _ in pieces(edge, RAIL, *span)
                          for side in (-GAUGE / 2, GAUGE / 2)]
                self.blades[node, setting] = {"mesh": blade, "color": COLORS["brass"],
                                              "transforms": copies(ui, places)}

        self.base = ui.mesh_shape("box", 0.4, 0.18, 0.5)
        self.arm = ui.mesh_shape("box", 0.06, 0.95, 0.06)
        self.knob = ui.mesh_shape("sphere", 0.09)
        self.deck = ui.mesh_shape("box", WIDTH, 0.14, LENGTH)
        self.frame = ui.mesh_shape("box", 0.7, 0.14, LENGTH - 0.2)
        self.board = ui.mesh_shape("box", WIDTH, 0.14, 0.08)
        self.wheel = ui.mesh_shape("cylinder", 0.17, 0.09)
        self.post = ui.mesh_shape("box", 0.06, 0.52, 0.06)
        self.grip = ui.mesh_shape("box", 0.28, 0.07, 0.07)
        self.tread = ui.mesh_shape("box", 0.22, 0.06, 0.6)
        self.bench = ui.mesh_shape("box", 0.55, 0.1, 0.3)
        self.bench_leg = ui.mesh_shape("box", 0.45, 0.12, 0.08)

        # The platform: floor and post have the sizes of their colliders, gates and railings are
        # drawn open, as two bars and two uprights, so that the wagon stays visible through them
        self.parts, self.bars = {}, {}
        for name, (size, _) in platform(Lift(), 0.).items():
            if name in ("deck", "post"):
                self.parts[name] = ui.mesh_shape("box", *size)
            else:
                wide, high, deep = size
                bar = ui.mesh_shape("box", wide, BAR, deep) if wide > deep else ui.mesh_shape("box", BAR, BAR, deep)
                self.bars[name] = bar, ui.mesh_shape("box", BAR, high, BAR), size
        deck = track.edges["deck"]
        self.deck_rail = ui.mesh_shape("box", 0.07, 0.07, deck.length)
        self.deck_middle = deck.pose(deck.length / 2)[0]
        self.handle = ui.mesh_shape("box", 0.14, 0.14, 0.14)
        self.call_head = ui.mesh_shape("box", 0.22, 0.25, 0.22)

    def draws(self, rail, target, alpha=1.):
        yield from self.static
        yield from self._lift(rail.lift, target, alpha)
        for node, setting in rail.switches.items():
            yield self.blades[node, setting]
        yield from self._lever(rail, target)
        yield from self._wagon(rail, target, alpha)

    def _lift(self, lift, target, alpha):
        height = lift.at(alpha)
        for name, (_, (x, y, z)) in platform(lift, height).items():
            if name in self.parts:
                # The floor stands a hair above the ground, to stay visible at the low landing
                rise, color = (0.012, "wood") if name == "deck" else (0., "iron")
                yield {"mesh": self.parts[name], "color": COLORS[color], "at": (x, y + rise, z)}
                continue
            bar, upright, (wide, high, deep) = self.bars[name]
            color = COLORS["iron" if name.startswith("side") else "brass"]
            for up in (0., high / 2 - BAR / 2):
                yield {"mesh": bar, "color": color, "at": (x, y + up, z)}
            along = (wide / 2 - BAR / 2, 0.) if wide > deep else (0., deep / 2 - BAR / 2)
            for end in (-1, 1):
                yield {"mesh": upright, "color": color, "at": (x + end * along[0], y, z + end * along[1])}
        x, _, z = self.deck_middle
        for side in (-GAUGE / 2, GAUGE / 2):
            yield {"mesh": self.deck_rail, "color": STEEL, "at": (x + side, height + 0.05, z)}
        handles = {"lock": COLORS["brass"], "up": COLORS["teal"], "down": COLORS["brick"]}
        for name, (low, high) in CONTROLS.items():
            y = (low[1] + high[1]) / 2 - (0.1 if name == "lock" and lift.locked else 0.)    # lock handle down
            yield {"mesh": self.handle, "color": lit(handles[name]) if target == name else handles[name],
                   "at": (high[0], height + y, (low[2] + high[2]) / 2)}
        for name, (low, high) in CALLS.items():
            yield {"mesh": self.call_head, "color": lit(COLORS["teal"]) if target == name else COLORS["teal"],
                   "at": tuple((a + b) / 2 for a, b in zip(low, high))}

    def _lever(self, rail, target):
        x, y, z = LEVER
        lean = LEAN if rail.switches["points"] == "branch" else -LEAN       # towards the side of the route
        angle = lean * math.tau
        tip = lambda length: (x + math.sin(angle) * length, y + 0.12 + math.cos(angle) * length, z)
        paint = lit if target == "lever" else str
        yield {"mesh": self.base, "color": COLORS["iron"], "at": (x, y + 0.09, z)}
        yield {"mesh": self.arm, "color": paint(COLORS["teal"]), "at": tip(0.47), "turn": (0, 0, -lean)}
        yield {"mesh": self.knob, "color": paint(COLORS["brass"]), "at": tip(0.95)}

    def _wagon(self, rail, target, alpha):
        centre, yaw = rail.pose(alpha)
        turn = yaw / math.tau

        def part(mesh, color, side, up, ahead, turned=turn):
            return {"mesh": mesh, "color": color, "at": shifted(centre, yaw, side, up, ahead), "turn": turned}

        body = lit(COLORS["wood"]) if target == "wagon" else COLORS["wood"]
        yield part(self.frame, COLORS["iron"], 0, 0.33, 0)
        yield part(self.deck, body, 0, 0.47, 0)
        for end in (-1, 1):
            yield part(self.board, COLORS["teal"], 0, 0.61, end * (LENGTH / 2 - 0.04))
            for side in (-GAUGE / 2, GAUGE / 2):
                yield part(self.wheel, STEEL, side, 0.25, end * WHEELBASE / 2, (turn, 0, 0.25))
        for low, high in STEP_BOXES:
            yield part(self.tread, lit(COLORS["brass"]) if target == "step" else COLORS["brass"], (low[0] + high[0]) / 2, 0.22, 0)
        yield part(self.bench_leg, COLORS["iron"], 0, 0.6, -0.08)
        yield part(self.bench, COLORS["brick"], 0, 0.7, -0.08)
        side, ahead = BRAKE_AT
        yield part(self.post, lit(COLORS["iron"]) if target == "brake" else COLORS["iron"], side, 0.8, ahead)
        # The handle lies across the post when the brake is on, along it when released
        yield part(self.grip, lit(COLORS["brass"]) if target == "brake" else COLORS["brass"], side, 1.08, ahead,
                   turn if rail.braked else turn + 0.25)
