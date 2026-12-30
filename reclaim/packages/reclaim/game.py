"""The game in its Script widget: inputs, clock, scene and texts of a frame."""
import math
import time

from .camera import Camera
from .clock import DAY_LENGTHS, DEFAULT_DAY, SPEEDS
from .model import World
from .quality import LEVELS, SAVE_KEY, Quality
from .rate import SAVE_KEY as RATE_KEY, FrameRate
from .render import Renderer
from .texts import translator
from .things import Things
from .town_panel import describe, draw_town

KEYS = ("left", "right", "up", "down", "w", "a", "s", "d", "z", "q", "e", "r", "t", "g", "f",
        "c", "ctrl", "pageup", "pagedown", "escape", "space", "1", "2", "3", "4")
DAY_KEY = "reclaim_day_choice"         # in ui.data, kept with the presentation; not the name of a channel
SCENE_HEIGHT = 571
CAMP = (66., 98.)            # first point looked at
BRUSH = 5.                  # metres around the pointer, to mark the waste
EASY = .012                 # part of the distance of the eye within which a small thing is found by the pointer
CHANNELS = ("tick", "minutes", "paused", "speed", "day_seconds", "hover_x", "hover_z",
            "cell_x", "cell_z", "altitude", "uploads", "eye_y", "distance", "quality", "fps",
            "left", "marked", "carried", "stored", "collecting", "chosen_agent", "chosen_item")


def register(ui):
    for name in CHANNELS:
        ui.register("reclaim_" + name, "out", kind="number")


class Game:
    def __init__(self):
        self.world = World()
        self.camera = Camera(*CAMP)
        self.renderer = Renderer()
        self.quality = Quality()
        self.rate = FrameRate()
        self.things = Things()
        self.collecting = False     # the pointer is the brush which marks the waste
        self.chosen = None          # ("agent" or "item", number)
        self.hovered = self.selected = None
        self.aim = None
        self.left_down = False

    def draw(self, ui):
        ui.capture_keys(keys=list(KEYS))
        dt = ui.dt()
        self.rate.frame(time.perf_counter())
        self.draw_header(ui, translator(ui.lang))
        self.world.advance(dt)
        self.move_camera(ui, dt)
        self.quality.watch(dt)
        hovered = self.hovered
        brush = BRUSH if self.collecting and self.aim else 0
        if brush:
            hovered = [v / self.world.terrain.cell_m for v in self.aim]
        things = self.things.draws(ui, self.world, self.camera, self.chosen, dt, brush)
        self.point(ui, self.renderer.draw(ui, self.world.terrain, self.camera, self.quality.level,
                                          hovered, self.selected, SCENE_HEIGHT, things, brush))
        if ui.key("escape"):
            self.clear()
        self.draw_footer(ui, translator(ui.lang))
        self.publish(ui)

    def draw_header(self, ui, tr):
        clock = self.world.clock
        if ui.key("space"):
            clock.paused = not clock.paused
        for key, speed in enumerate(SPEEDS, 1):
            if ui.key(str(key)):
                clock.speed = speed
        saved = ui.data.get(DAY_KEY)
        clock.day_seconds = saved if saved in DAY_LENGTHS else DEFAULT_DAY
        day, minute = divmod(clock.minutes, 1440)
        if ui.button(tr("day", clock.day_seconds // 60)) or ui.key("t"):
            following = (DAY_LENGTHS.index(clock.day_seconds) + 1) % len(DAY_LENGTHS)
            clock.day_seconds = ui.data[DAY_KEY] = DAY_LENGTHS[following]
        ui.same_line()
        quality = self.quality
        quality.choose(ui.data.get(SAVE_KEY))
        shown = tr(quality.level.name)
        if ui.button(tr("quality", tr("auto", shown) if quality.choice == "auto" else shown)) or ui.key("g"):
            ui.data[SAVE_KEY] = quality.following()
        ui.same_line()
        ui.text(tr("time", day + 1, *divmod(minute, 60), tr("paused") if clock.paused else f"×{clock.speed}"))
        if ui.key("f"):
            ui.data[RATE_KEY] = not ui.data.get(RATE_KEY)
        if ui.data.get(RATE_KEY):
            ui.same_line()
            ui.text(tr("rate", self.rate.fps, self.rate.worst), color="#9BB0B4")
        draw_town(self, ui, tr)

    def clear(self):
        self.selected = self.chosen = None
        self.collecting = False

    def move_camera(self, ui, dt):
        def way(more, less):
            return any(map(ui.key_down, more)) - any(map(ui.key_down, less))

        self.camera.update(self.world.terrain, dt, side=way(("right", "d"), ("left", "a", "q")),
                           ahead=way(("up", "w", "z"), ("down", "s")), turn=way("r", "e"),
                           tilt=way(("pageup",), ("pagedown",)), notches=ui.wheel(), aim=self.aim)

    def point(self, ui, hit):
        """Follow the pointer: a left press selects what is there, or marks the waste around while collecting;
        the right button clears everything."""
        before, self.hovered, self.aim = self.aim, None, None
        left = right = False
        seen = None
        if hit:
            (x, _, z), (left, right), seen = hit
            self.hovered, self.aim = self.world.terrain.cell(x, z), (x, z)
        if self.collecting:
            if left and self.aim:
                self.world.settlement.brush(before if self.left_down and before else self.aim, self.aim, BRUSH,
                                            wanted=not ui.key_down("ctrl"))
        elif left and not self.left_down:
            self.chosen = seen or self.nearest()
            self.selected = None if self.chosen else self.hovered
        if right:
            self.clear()
        self.left_down = left

    def nearest(self):
        """The waste next to the pointer: from afar, a piece is too small to be aimed at."""
        reach = EASY * math.dist(self.camera.eye, self.camera.target)
        away, found = min(((math.dist((item.x, item.z), self.aim), item.id) for item in self.world.settlement.items
                           if not item.gone), default=(math.inf, 0)) if self.aim else (math.inf, 0)
        return ("item", found) if away < reach else None

    def draw_footer(self, ui, tr):
        terrain, town = self.world.terrain, self.world.settlement
        cell = self.selected or self.hovered
        if self.chosen and self.chosen[0] == "item" and town.items[self.chosen[1]].gone:
            self.chosen = None
        if self.collecting:
            ui.text(tr("brush"))
        elif self.chosen:
            ui.text(describe(tr, town, self.chosen))
        elif cell:
            ui.text(tr("cell", *cell, self.altitude(cell), 100 * terrain.slope(cell)))
        else:
            ui.text(tr("no_cell"))
        if town.reason:
            ui.text(tr(town.reason), color="#E8A33D")
        else:
            ui.text(tr("keys"), color="#9BB0B4")

    def altitude(self, cell):
        terrain = self.world.terrain
        return terrain.height(*((v + .5) * terrain.cell_m for v in cell))

    def publish(self, ui):
        clock, camera = self.world.clock, self.camera
        hovered, selected = self.hovered or (-1, -1), self.selected or (-1, -1)
        town, (kind, number) = self.world.settlement, self.chosen or (None, -1)
        values = (clock.tick, clock.minutes, int(clock.paused), clock.speed, clock.day_seconds, *hovered, *selected,
                  self.altitude(self.selected) if self.selected else 0, self.renderer.uploads, camera.eye[1], camera.distance,
                  LEVELS.index(self.quality.level), self.rate.fps, town.left,
                  sum(item.kg for item in town.items if item.marked), town.carried, town.depot.total, int(self.collecting),
                  *(number if kind == wanted else -1 for wanted in ("agent", "item")))
        for name, value in zip(CHANNELS, values):
            ui.shared["reclaim_" + name] = value
