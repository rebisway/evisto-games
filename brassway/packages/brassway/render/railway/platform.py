"""Platform of the goods lift, its gates, handles and call posts."""
from ...physics.platform import platform
from ...sim.aim import CALLS, CONTROLS
from ...sim.level import COLORS
from ...sim.lift import Lift
from .meshes import GAUGE, STEEL, lit
from .parts import block, call_head, handle, planks, rail_bar, upright
from .profile import rail

BAR = 0.08                  # thickness of the bars of gates and railings


class PlatformView:
    def __init__(self, ui, track):
        # The platform: floor and post have the sizes of their colliders, gates and railings are
        # drawn open, as two round bars and two balusters, so that the wagon stays visible through them
        self.parts, self.bars = {}, {}
        for name, (size, _) in platform(Lift(), 0.).items():
            if name == "deck":
                self.parts[name] = planks(ui, *size, 12)
            elif name == "post":
                self.parts[name] = block(ui, *size, 0.05)
            else:
                wide, high, deep = size
                self.bars[name] = rail_bar(ui, max(wide, deep), wide > deep), upright(ui, high), size
        deck = track.edges["deck"]
        self.deck_rail = rail(ui, deck.length)
        self.deck_middle = deck.pose(deck.length / 2)[0]
        self.handle = handle(ui)
        self.call_head = call_head(ui)

    def draws(self, lift, target, alpha):
        height = lift.at(alpha)
        for name, (_, (x, y, z)) in platform(lift, height, alpha).items():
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
            yield {"mesh": self.deck_rail, "color": STEEL, "at": (x + side, height - 0.033, z)}
        handles = {"lock": COLORS["brass"], "up": COLORS["teal"], "down": COLORS["brick"]}
        for name, (low, high) in CONTROLS.items():
            y = (low[1] + high[1]) / 2 - (0.1 if name == "lock" and lift.locked else 0.)    # lock handle down
            yield {"mesh": self.handle, "color": lit(handles[name]) if target == name else handles[name],
                   "at": (high[0], height + y, (low[2] + high[2]) / 2)}
        for name, (low, high) in CALLS.items():
            yield {"mesh": self.call_head, "color": lit(COLORS["teal"]) if target == name else COLORS["teal"],
                   "at": tuple((a + b) / 2 for a, b in zip(low, high))}
