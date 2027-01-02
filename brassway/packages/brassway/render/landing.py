"""Lamps of the platform post: low, high, lock, wagon brake, chock. The one which refuses a command blinks."""
from .geometry import BRASS, IRON, LAMP, PAINT, Builder

X, ABOVE = -1.8, 1.75           # of the post, over the floor of the platform
PLACES = {name: 29.5 + 0.25 * i for i, name in enumerate(("low", "high", "lock", "brake", "chock"))}
# Notice of a refusal -> lamp which tells it
CAUSES = {"loose": "brake", "chock_open": "chock", "locked": "lock", "lock_unaligned": "lock", "there": "", "latched": ""}
LIT, DARK, ALARM = "#FFC45A", "#3A342A", "#FF3B28"
BLINK = 10                      # simulation steps of each half of a blink


def _symbol(b, name, z):
    """The engraving under a lamp, seen from the track."""
    def bar(y0, y1, z0, z1):
        b.box((X, y0, z + z0), (X + 0.03, y1, z + z1), 0, "")
    if name in ("low", "high"):
        bar(-0.24, -0.12, -0.01, 0.01)
        level = -0.26 if name == "low" else -0.12
        bar(level, level + 0.025, -0.07, 0.07)
    elif name == "lock":
        bar(-0.24, -0.17, -0.06, 0.06)
        bar(-0.17, -0.11, -0.05, -0.03)
        bar(-0.17, -0.11, 0.03, 0.05)
        bar(-0.12, -0.10, -0.05, 0.05)
    elif name == "brake":       # a wheel and the shoe pressed on it
        b.disc((X + 0.015, -0.18, z - 0.015), (1., 0., 0.), 0.055, 0.03, 0, "", 12)
        bar(-0.24, -0.12, 0.05, 0.072)
    else:                       # chock: a stepped wedge
        for i in range(4):
            bar(-0.24 + 0.03 * i, -0.21 + 0.03 * i, -0.07 + 0.035 * i, 0.07)


def lit(rail):
    """Names of the lamps which are lit."""
    lift = rail.lift
    return {name for name, on in (("low", lift.floor == "low"), ("high", lift.floor == "high"),
                                  ("lock", lift.locked), ("brake", rail.braked), ("chock", rail.freight.chocked)) if on}


class LandingView:
    def __init__(self, ui):
        def mesh(b):
            return ui.mesh_upload(b.batches[0, "", ""])
        board, brass, lamp = Builder(), Builder(), Builder()
        board.box((X - 0.05, -0.3, 29.34), (X, 0.14, 30.66), 0, "")
        board.rod((X - 0.03, -ABOVE, 29.36), (X - 0.03, -0.3, 29.36), 0.025, 0, "", 8)
        board.rod((X - 0.03, -ABOVE, 30.64), (X - 0.03, -0.3, 30.64), 0.025, 0, "", 8)
        for name, z in PLACES.items():
            _symbol(brass, name, z)
        lamp.disc((0., 0., 0.), (1., 0., 0.), 0.06, 0.05, 0, "", 12)
        self.board, self.brass, self.lamp = mesh(board), mesh(brass), mesh(lamp)

    def draws(self, rail):
        height = rail.lift.height + ABOVE
        yield {"mesh": self.board, "at": (0., height, 0.), "color": "#2B3034", "params": (IRON, 0, 0, 0)}
        yield {"mesh": self.brass, "at": (0., height, 0.), "color": "#C29A4B", "params": (BRASS, 0, 0, 0)}
        on = lit(rail)
        alarm = CAUSES.get(rail.notice, "")
        blinking = (rail.shown // BLINK) % 2 == 0
        for name, z in PLACES.items():
            color = (ALARM if blinking else DARK) if name == alarm else LIT if name in on else DARK
            yield {"mesh": self.lamp, "at": (X + 0.01, height, z), "color": color,
                   "params": (PAINT if color == DARK else LAMP, 0, 0, 0), "shadow": False}
