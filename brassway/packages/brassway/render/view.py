"""The district seen through the eyes of the walker. Reads the simulation and never changes it."""
import math

from .build import BuildView
from .winch import WinchView
from .effects import Steam
from .engine import EngineView
from .tipper import TipperView
from .freight import FreightView
from .landing import LandingView
from .disc import Disc
from .locks import LocksView
from .papers import PapersView
from .shader import IMAGES, SHADER, SUN
from .props import Props
from .railway import RailView
from .geometry import SECTOR
from ..scenery import build
from ..physics.body import WORLD

FINE = 24.                  # metres: small parts of the sectors further than this are not drawn
FOV = 65                    # degrees, from bottom to top
SKY = "#B9CBD4"
PICTURE = "@brassway.view"
SHADOWS = 30.               # radius of the shadowed ball around the walker, in metres


class View:
    def __init__(self):
        self.draws = self.yard = self.site = self.winch = self.freight = self.engine = self.tipper = None

    def build(self, ui):
        """The static district as one mesh per material, colour and zone, then what moves."""
        self.draws = build().upload(ui)
        shadows = [draw for draw, sector in build(coarse=True).upload(ui)
                   if draw.get("shadow", True) and not draw["color"][7:]]
        for draw, _ in self.draws:
            if draw["color"][7:]:           # see-through: drawn last and casts no shadow
                draw["blend"] = True
            draw["shadow"] = False
        # The shadows come from the lighter twin, which is never shown
        self.draws += [({**draw, "shown": False}, None) for draw in shadows]
        self.props, self.steam = Props(ui, WORLD), Steam(ui)

    def district(self, eye):
        """The static draws seen from `eye`, which the shader also needs for its level of detail."""
        for draw, sector in self.draws:
            # Distance to the nearest point of the sector
            if sector is None or math.hypot(*(max(abs(c - e) - SECTOR / 2, 0.)
                                              for c, e in zip(sector, (eye[0], eye[2])))) < FINE:
                draw["params"] = (draw["params"][0], *eye)
                yield draw

    def draw(self, ui, simulation, target, height, camera=None, pictured=False, ghost=None):
        """`camera`: (eye, target) in place of the walker's. `pictured`: render the off-screen image `PICTURE` instead of showing the view, for a menu to draw over it."""
        if self.draws is None:
            self.build(ui)
            self.yard = RailView(ui, simulation.rail.track)
            self.site = BuildView(ui)
            self.winch = WinchView(ui)
            self.engine = EngineView(ui)
            self.tipper = TipperView(ui)
            self.freight = FreightView(ui)
            self.landing = LandingView(ui)
            self.disc = Disc(ui)
            self.locks = LocksView(ui)
            self.papers = PapersView(ui)
        rail, alpha = simulation.rail, simulation.alpha
        eye, look = camera or (simulation.eye(alpha), simulation.target(alpha))
        # hover makes the view the area a click captures the mouse on
        where = ({"name": PICTURE[1:], "shown": False, "height": height} if pictured
                 else {"height": height, "hover": True})
        ui.scene3d([*self.district(eye), *self.yard.draws(rail, target, alpha),
                    *self.site.draws(simulation.assembly, ghost),
                    *self.winch.draws(rail.lift, alpha), *self.engine.draws(rail.lift), *self.tipper.draws(rail.freight.tipper),
                    *self.freight.draws(rail.freight, rail, alpha),
                    *self.landing.draws(rail), *self.disc.draws(rail, ui.time()), *self.locks.draws(rail, ui.time()), *self.papers.draws(eye),
                    {"soft": f"{WORLD}/guide", "color": "#F2B632", "params": (0, 0, 0, 0)}, *self.props.draws,
                    *self.steam.draws(ui)], eye=eye, target=look, fov=FOV, near=0.08, far=200, **where,
                   background=SKY, shader=SHADER, images=IMAGES, repeat=True, light=SUN, shadow=(eye[0], 0, eye[2], SHADOWS), samples=4)
