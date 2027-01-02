"""The disc of the switch, which turns with the lever."""
from ..sim.aim import LEVER
from .geometry import BRASS, IRON, Builder

DISC = LEVER[0], 1.6, LEVER[2] + 0.45
SPEED = 2.                      # half turns of the disc per second, in share of one


class Disc:
    def __init__(self, ui):
        def mesh(b):
            return ui.mesh_upload(b.batches[0, "", ""])
        post = Builder()
        post.rod((DISC[0], 0., DISC[2]), (DISC[0], DISC[1] - 0.25, DISC[2]), 0.035, 0, "", 8)
        self.post = mesh(post)
        plate, goods, works = Builder(), Builder(), Builder()
        plate.disc((0., 0., 0.), (0., 0., 1.), 0.26, 0.04, 0, "", 20)
        # One face for the goods lift: an arrow up. The other for the works: a roof and its chimney
        goods.box((-0.025, -0.16, -0.035), (0.025, 0.04, -0.02), 0, "")
        for i in range(4):
            goods.box((-0.11 + 0.03 * i, 0.04 + 0.03 * i, -0.035), (0.11 - 0.03 * i, 0.07 + 0.03 * i, -0.02), 0, "")
        works.box((-0.13, -0.13, 0.02), (0.13, 0.0, 0.035), 0, "")
        works.box((0.05, 0.0, 0.02), (0.11, 0.16, 0.035), 0, "")
        for i in range(3):
            works.box((-0.13, 0.0 + 0.03 * i, 0.02), (-0.01 - 0.04 * i, 0.03 + 0.03 * i, 0.035), 0, "")
        self.disc = (mesh(plate), "#8C2F22"), (mesh(goods), "#F2E3B8"), (mesh(works), "#F2E3B8")
        self.turned, self.time = 0., None

    def draws(self, rail, time):
        dt = 0. if self.time is None else max(0., time - self.time)
        self.time = time
        wanted = 0. if rail.switches["points"] == "main" else 1.
        self.turned += max(-SPEED * dt, min(SPEED * dt, wanted - self.turned))
        yield {"mesh": self.post, "color": "#2B3034", "params": (IRON, 0, 0, 0)}
        for mesh, color in self.disc:
            # Half a turn, in turns as the draws count them
            yield {"mesh": mesh, "at": DISC, "turn": self.turned / 2, "color": color, "params": (BRASS, 0, 0, 0)}
