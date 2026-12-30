"""The game in its Script widget: inputs, clock, scene and texts of a frame."""
import time

from .camera import Camera
from .clock import DAY_LENGTHS, DEFAULT_DAY, SPEEDS
from .model import World
from .quality import LEVELS, SAVE_KEY, Quality
from .rate import SAVE_KEY as RATE_KEY, FrameRate
from .render import Renderer
from .texts import translator

KEYS = ("left", "right", "up", "down", "w", "a", "s", "d", "z", "q", "e", "r", "t", "g", "f",
        "pageup", "pagedown", "escape", "space", "1", "2", "3", "4")
DAY_KEY = "reclaim_day_choice"         # in ui.data, kept with the presentation; not the name of a channel
SCENE_HEIGHT = 604
OVERVIEW = (262., 262.)     # first point looked at
CHANNELS = ("tick", "minutes", "paused", "speed", "day_seconds", "hover_x", "hover_z",
            "cell_x", "cell_z", "altitude", "uploads", "eye_y", "distance", "quality", "fps")


def register(ui):
    for name in CHANNELS:
        ui.register("reclaim_" + name, "out", kind="number")


class Game:
    def __init__(self):
        self.world = World()
        self.camera = Camera(*OVERVIEW)
        self.renderer = Renderer()
        self.quality = Quality()
        self.rate = FrameRate()
        self.hovered = self.selected = None
        self.aim = None
        self.left_down = False

    def draw(self, ui):
        ui.capture_keys(keys=list(KEYS))
        dt = ui.dt()
        self.rate.frame(time.perf_counter())
        self.draw_header(ui, translator(ui.lang))
        self.world.clock.advance(dt)
        self.move_camera(ui, dt)
        self.quality.watch(dt)
        self.point(self.renderer.draw(ui, self.world.terrain, self.camera, self.quality.level,
                                      self.hovered, self.selected, SCENE_HEIGHT))
        if ui.key("escape"):
            self.selected = None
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

    def move_camera(self, ui, dt):
        def way(more, less):
            return any(map(ui.key_down, more)) - any(map(ui.key_down, less))

        self.camera.update(self.world.terrain, dt, side=way(("right", "d"), ("left", "a", "q")),
                           ahead=way(("up", "w", "z"), ("down", "s")), turn=way("r", "e"),
                           tilt=way(("pageup",), ("pagedown",)), notches=ui.wheel(), aim=self.aim)

    def point(self, hit):
        """Follow the pointer: a left press selects its cell, the right button clears the selection."""
        self.hovered = self.aim = None
        left = right = False
        if hit:
            _, _, x, _, z, left, right = hit
            self.hovered, self.aim = self.world.terrain.cell(x, z), (x, z)
        if left and not self.left_down:
            self.selected = self.hovered
        if right:
            self.selected = None
        self.left_down = left

    def draw_footer(self, ui, tr):
        terrain = self.world.terrain
        cell = self.selected or self.hovered
        if cell:
            ui.text(tr("cell", *cell, self.altitude(cell), 100 * terrain.slope(cell)))
        else:
            ui.text(tr("no_cell"))
        ui.text(tr("keys"), color="#9BB0B4")

    def altitude(self, cell):
        terrain = self.world.terrain
        return terrain.height(*((v + .5) * terrain.cell_m for v in cell))

    def publish(self, ui):
        clock, camera = self.world.clock, self.camera
        hovered, selected = self.hovered or (-1, -1), self.selected or (-1, -1)
        values = (clock.tick, clock.minutes, int(clock.paused), clock.speed, clock.day_seconds, *hovered, *selected,
                  self.altitude(self.selected) if self.selected else 0, self.renderer.uploads, camera.eye[1], camera.distance,
                  LEVELS.index(self.quality.level), self.rate.fps)
        for name, value in zip(CHANNELS, values):
            ui.shared["reclaim_" + name] = value
