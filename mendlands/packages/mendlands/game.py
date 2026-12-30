"""The game in its Script widget: inputs, clock, scene and texts of a frame."""
import math
import time

from . import basins
from .animals import KINDS
from .basins import RADIUS
from .camera import Camera
from .clock import DAY_LENGTHS, DEFAULT_DAY, SPEEDS
from .flight import DoubleClick
from .knowledge_window import KnowledgeWindow
from .market_window import MarketWindow
from .missions_window import STUCK, Guide, MissionsWindow
from .model import World
from .nature_view import NatureView
from .pipes import SAME
from .places import PLANS
from .pollution import ACRE, SPOTS
from .pond import POND, depth
from .quality import LEVELS, SAVE_KEY, Quality
from .rate import SAVE_KEY as RATE_KEY, FrameRate
from .render import Renderer
from .road import PIECE, PIECES, SOFT
from .saving import Saving
from .shelter_window import ShelterWindow
from .shop_window import ShopWindow
from .store_window import StoreWindow
from .texts import translator
from .things import Things
from .toolbar import GOOD, PALE, SHORT, TEXT, Toolbar
from .town_panel import BASIN, PIPE, ROAD, SOIL, amounts, describe, draw_town, growing
from .visit import VIEWS, Visit, draw_visit
from .window import SHARE

KEYS = ("left", "right", "up", "down", "w", "a", "s", "d", "z", "q", "e", "r", "t", "g", "f",
        "c", "x", "v", "b", "p", "n", "o", "h", "i", "m", "j", "k", "u", "y", "ctrl", "shift", "pageup", "pagedown", "escape", "space", "1", "2", "3", "4")
DAY_KEY = "mendlands_day_choice"         # in ui.data, kept with the presentation; not the name of a channel
SCENE_HEIGHT = 556
SCENE_SHAPE = .4544         # the same, against the width of the widget
CAMP = (66., 98.)            # first point looked at
BRUSH = 5.                  # metres around the pointer, to mark the waste
HOLE = 1.2                  # the same to show where a seed goes, and to take it back
ASKED = 4.                  # seconds to confirm a new game
EASY = .012                 # part of the distance of the eye within which a small thing is found by the pointer
CHANNELS = ("tick", "minutes", "paused", "speed", "day_seconds", "hover_x", "hover_z",
            "cell_x", "cell_z", "altitude", "uploads", "eye_y", "distance", "quality", "fps",
            "left", "marked", "carried", "stored", "collecting", "chosen_agent", "chosen_item", "chosen_ruin", "in_ruins", "ordered", "view", "followed", "seeds", "spots", "trees", "living", "water", "sites", "built", "capacity", "barrows", "orders", "boards", "basins", "basin_water", "buckets", "rain", "window", "pipes", "barrels", "drinking", "filter", "tower", "sheets", "missions", "goals", "people", "beds", "known", "improved", "gardens", "portions", "vegetables",
            "road", "firm", "credits", "exchanges", "surveyed", "risk", "treated", "species", "animals")


def terrain_water(world):
    """Metres of water in the middle of the pond."""
    return depth(world.terrain, *POND)


def register(ui):
    for name in CHANNELS:
        ui.register("mendlands_" + name, "out", kind="number")


class Game:
    def __init__(self):
        self.world = World()
        self.camera = Camera(*CAMP)     # the one above the ground
        self.visit = Visit()
        self.renderer = Renderer()
        self.quality = Quality()
        self.rate = FrameRate()
        self.things = Things()
        self.nature = NatureView()
        self.saving = Saving()
        self.bar, store = Toolbar(), StoreWindow()
        self.windows = {"depot": store, "storage": store, "craft_shop": ShopWindow(), "missions": MissionsWindow(), "shelter": ShelterWindow(),
                        "knowledge": KnowledgeWindow(), "market": MarketWindow()}      # by kind of place
        self.guide = Guide()
        self.rising = None          # the chosen site: its window does not open by itself once it is built
        self.begun = False          # the saved game has been looked for
        self.asked = 0.             # seconds left to confirm a new game
        self.collecting = False     # the pointer is the brush which marks the waste
        self.planting = None        # kind of the seed in the hand
        self.placing = None         # kind of the place to build
        self.points = []            # of the pipe which is being drawn, the first one in some water
        self.turn = math.pi         # of this place
        self.refused = None         # why the last one could not be planted, or the place cannot stand there
        self.chosen = None          # ("agent", "item", "ruin", "place", "missions" or "knowledge", number)
        self.hovered = self.selected = None
        self.aim = None
        self.left_down = False
        self.double = DoubleClick()

    def draw(self, ui):
        if not self.begun:
            self.begun = True
            self.world = self.saving.resume(ui, self.camera) or self.world
        ui.capture_keys(keys=list(KEYS))
        dt = ui.dt()
        self.asked = max(0., self.asked - dt)
        self.rate.frame(time.perf_counter())
        self.draw_header(ui, translator(ui.lang))
        self.world.advance(dt)
        self.guide.watch(self.world.missions, self.world.settlement, 0. if self.world.clock.paused else dt)
        self.move_camera(ui, dt)
        camera = self.seen_by
        self.quality.watch(dt)
        hovered = self.hovered
        brush = (BRUSH if self.collecting else HOLE if self.planting else RADIUS if self.placing == BASIN else HOLE if self.placing == PIPE else 0) if self.aim else 0
        if brush:
            hovered = [v / self.world.terrain.cell_m for v in self.aim]
        self.things.planned = self.plan()
        self.things.laying = [*self.points, self.aim] if self.points and self.aim else self.points
        things = self.things.draws(ui, self.world, camera, self.chosen, dt, brush if self.collecting else 0, self.visit)
        things += self.nature.draws(ui, self.world.settlement, camera, self.quality.level, dt)
        opened = self.opened
        if opened:                  # its window stands beside the scene
            ui.begin_columns([1 - SHARE, SHARE])
        self.point(ui, self.renderer.draw(ui, self.world.terrain, camera, self.quality.level,
                                          hovered, self.selected, SCENE_HEIGHT, things, brush, self.nature.mirror))
        if opened:
            ui.next_column()
            if not self.windows[opened.kind].draw(ui, translator(ui.lang), self, opened, SCENE_SHAPE / SHARE):
                self.chosen = None
            ui.end_columns()
        turning = self.visit.look(ui, not (self.collecting or self.planting or self.placing))
        self.approach(turning or self.left_down)
        if ui.key("escape"):
            self.clear()
        self.draw_footer(ui, translator(ui.lang))
        self.saving.watch(ui, self.world, self.camera, dt, self.when(translator(ui.lang)))
        self.publish(ui)

    def plan(self):
        """The place in the hand where the pointer is, and whether it can stand there."""
        if not self.placing or not self.aim:
            return None
        if self.placing == BASIN:
            self.refused = basins.refusal(self.world.settlement, *self.aim)
            return None
        if self.placing in (PIPE, ROAD, SOIL):
            return None
        place = self.world.settlement.placed(self.placing, *self.aim, self.turn)
        self.refused = self.world.settlement.refuses(place)
        return place, not self.refused

    def approach(self, left):
        """A double click brings the camera close to what is under the pointer, from above or in flight."""
        view = self.visit.view
        if self.collecting or self.planting or self.placing or view not in (None, "fly"):
            return
        aim = self.aim or (self.visit.ahead(self.world.terrain) if view and left and not self.double.down else None)
        aim = self.double.press(left, aim, time.perf_counter())
        if aim and view:
            self.visit.fly_to(self.world.terrain, *aim)
        elif aim:
            self.camera.fly_to(*aim)

    @property
    def opened(self):
        """The chosen place whose window is open, the missions or the knowledge, or None."""
        kind, number = self.chosen or (None, 0)
        if kind in ("missions", "knowledge"):
            return self.world.missions if kind == "missions" else self.world.settlement.learned
        place = self.world.settlement.yard.places[number] if kind == "place" else None
        if place is None or not place.built:
            self.rising = place
            return None
        return place if place.kind in self.windows and place is not self.rising else None

    def open(self, place):
        """Choose a place, or nothing."""
        self.clear()
        if place:
            self.rising, self.chosen = None, ("place", self.world.settlement.yard.places.index(place))

    def open_page(self, kind):
        """Open the window of the missions or of the knowledge, or close it."""
        opened = self.chosen == (kind, 0)
        self.clear()
        self.windows["missions"].chosen = None
        self.chosen = None if opened else (kind, 0)

    def look_at(self, x, z):
        """Bring the eye to a place, from above or in flight."""
        if self.visit.view == "fly":
            self.visit.fly_to(self.world.terrain, x, z)
        else:
            self.camera.fly_to(x, z)

    def follow(self, agent):
        """Choose somebody and look at them."""
        self.clear()
        self.chosen = "agent", agent.id
        self.camera.x, self.camera.z, self.camera.approach = agent.x, agent.z, None
        if self.visit.view == "fly":
            self.visit.fly_to(self.world.terrain, agent.x, agent.z)
        elif self.visit.view:
            self.visit.follow(self.world.settlement, agent.id)

    @property
    def seen_by(self):
        """The camera of the picture."""
        return self.visit.camera if self.visit.view else self.camera

    def when(self, tr):
        day, minute = divmod(self.world.clock.minutes, 1440)
        return tr("when", day + 1, *divmod(minute, 60)) + (tr("raining") if self.world.settlement.rain else "")

    def restart(self):
        """A new game. The former one stays among the saved versions."""
        self.world, self.camera, self.visit, self.guide = World(), Camera(*CAMP), Visit(), Guide()
        self.things.forget()
        self.clear()
        self.saving.begin(self.world.clock.tick)

    def draw_header(self, ui, tr):
        clock, bar, quality = self.world.clock, self.bar, self.quality
        bar.begin(ui)
        if bar.add("play" if clock.paused else "pause", tr("go_on" if clock.paused else "stop"), tr("space"), on=clock.paused) or ui.key("space"):
            clock.paused = not clock.paused
        if bar.add("speed", tr("speed", clock.speed), "1–4", badge=f"×{clock.speed}"):
            clock.speed = SPEEDS[(SPEEDS.index(clock.speed) + 1) % len(SPEEDS)]
        for key, speed in enumerate(SPEEDS, 1):
            if ui.key(str(key)):
                clock.speed = speed
        saved = ui.data.get(DAY_KEY)
        clock.day_seconds = saved if saved in DAY_LENGTHS else DEFAULT_DAY
        if bar.add("day", tr("day", clock.day_seconds // 60), "T", badge=f"{clock.day_seconds // 60} min"):
            following = (DAY_LENGTHS.index(clock.day_seconds) + 1) % len(DAY_LENGTHS)
            clock.day_seconds = ui.data[DAY_KEY] = DAY_LENGTHS[following]
        quality.choose(ui.data.get(SAVE_KEY))
        shown = tr(quality.level.name)
        if bar.add("quality", tr("quality", tr("auto", shown) if quality.choice == "auto" else shown), "G"):
            ui.data[SAVE_KEY] = quality.following()
        draw_visit(self, bar, tr)
        if bar.add("new_game", tr("sure" if self.asked else "new_game"), on=bool(self.asked)):
            if self.asked:
                self.restart()
            self.asked = 0. if self.asked else ASKED
        bar.gap()
        draw_town(self, bar, tr)
        town = self.world.settlement
        if ui.key("f"):
            ui.data[RATE_KEY] = not ui.data.get(RATE_KEY)
        last = ((tr("rate", self.rate.fps, self.rate.worst), PALE) if ui.data.get(RATE_KEY)
                else (tr("trees", town.nature.trees, 100 * town.nature.living), GOOD))
        bar.figures((self.when(tr) + tr("meals", int(town.meals.portions)), SHORT if town.meals.low else TEXT), (tr("depot", town.yard.total, town.yard.capacity, town.left), TEXT), last, self.guide.line(tr, self.world.missions))
        bar.end()

    def clear(self):
        self.selected = self.chosen = self.planting = self.placing = self.refused = None
        self.collecting, self.points = False, []

    def move_camera(self, ui, dt):
        if self.visit.view:
            self.visit.update(ui, self.world.settlement, min(1., self.world.clock.pending_ticks), self.things.time, dt)
            return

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
        elif self.planting:
            if left and self.aim and not self.left_down:
                town = self.world.settlement
                if ui.key_down("ctrl"):
                    self.refused = town.leave_bare(*self.aim, HOLE)
                else:
                    self.refused = town.sow(self.planting, *self.aim)
        elif self.placing == BASIN:
            if left and self.aim and not self.left_down:
                town = self.world.settlement
                if ui.key_down("ctrl"):
                    town.stop_digging(*self.aim)
                else:
                    town.dig(*self.aim)
        elif self.placing == PIPE:
            if left and self.aim and not self.left_down:
                if ui.key_down("ctrl"):
                    self.points = []
                    self.world.settlement.take_up(*self.aim)
                else:
                    self.draw_pipe(self.aim)
        elif self.placing in (ROAD, SOIL):
            pass                # ordered as a whole, with their button
        elif self.placing:
            if left and self.aim and not self.left_down:
                town = self.world.settlement
                self.refused = town.build(self.placing, *self.aim, self.turn)
                if not self.refused:
                    self.placing, self.chosen = None, ("place", len(town.yard.places) - 1)
        elif left and not self.left_down:
            self.chosen, self.rising = seen or self.nearest(), None
            self.selected = None if self.chosen or self.visit.view else self.hovered
        if right:
            self.clear()
        if self.visit.view:         # no cell under the pointer on foot
            self.hovered = None
        self.left_down = left

    def draw_pipe(self, point):
        """One more click on the way of a pipe. It ends in some water, or where the player clicks twice."""
        town, points = self.world.settlement, self.points
        end = town.pipes.vessel(*point)
        self.refused = None
        if not points:
            if end:
                self.points = [point]
            else:
                self.refused = "pipe_source"
            return
        again = len(points) > 1 and math.dist(point, points[-1]) < SAME
        if not again:
            points.append(point)
        if end or again:
            self.refused, self.points = town.lay(points, end), []

    def nearest(self):
        """The waste next to the pointer: from afar, a piece is too small to be aimed at."""
        reach = EASY * math.dist(self.camera.eye, self.camera.target)
        away, found = min(((math.dist((item.x, item.z), self.aim), item.id) for item in self.world.settlement.items
                           if item.loose), default=(math.inf, 0)) if self.aim else (math.inf, 0)
        return ("item", found) if away < reach else None

    def draw_footer(self, ui, tr):
        terrain, town = self.world.terrain, self.world.settlement
        cell = self.selected or self.hovered
        if self.chosen and self.chosen[0] == "item" and town.items[self.chosen[1]].gone:
            self.chosen = None
        if self.chosen and self.chosen[0] == "ruin" and town.whole[self.chosen[1]] and not town.holding[self.chosen[1]]:
            self.chosen = None
        if self.collecting:
            ui.text(tr("brush"))
        elif self.planting:
            ui.text(tr(self.refused or "plant_help"), color="#E8A33D" if self.refused else None)
        elif self.placing == BASIN:
            ui.text(tr("to_dig", tr(self.refused or "dig_help"), 1000 * town.watering.barrels.volume), color="#E8A33D" if self.refused else None)
        elif self.placing == PIPE:
            self.draw_pipe_help(ui, tr, town.pipes)
        elif self.placing in (ROAD, SOIL):
            self.draw_ground_help(ui, tr, town)
        elif self.placing:
            ui.text(tr("to_build", tr(self.placing), amounts(tr, PLANS[self.placing].cost), tr(self.refused or ("sheet_help" if self.placing == "rain_sheet" else "place_help"))),
                    color="#E8A33D" if self.refused else None)
        elif self.chosen:
            ui.text(describe(tr, town, self.chosen))
        elif cell:
            ui.text(tr("cell", *cell, self.altitude(cell), 100 * terrain.slope(cell))
                    + growing(tr, town, *((v + .5) * terrain.cell_m for v in cell)))
        else:
            ui.text(tr("on_foot" if self.visit.view else "no_cell"))
        self.draw_notice(ui, tr, town)

    def draw_notice(self, ui, tr, town):
        """What goes wrong, else a hint, else the keys."""
        goal = self.world.missions.goal
        if town.reason:
            ui.text(tr(town.reason), color="#E8A33D")
        elif self.saving.failed:
            ui.text(tr("not_saved"), color="#E8A33D")
        elif goal and self.guide.still > STUCK:
            ui.text(tr("hint_" + goal.name), color="#E8A33D")
        else:
            ui.text(tr({None: "keys", "fly": "fly_keys"}.get(self.visit.view, "foot_keys")), color="#9BB0B4")

    def draw_pipe_help(self, ui, tr, pipes):
        """What the pipe in the hand takes, or how to begin one."""
        points = self.things.laying
        if len(points) < 2 or math.dist(*points[-2:]) < .1:
            ui.text(tr("to_lay", tr(self.refused or "pipe_help"), pipes.free, pipes.free_pumps), color="#E8A33D" if self.refused else None)
            return
        line = pipes.drawn(points, pipes.vessel(*points[-1]))
        short = line.pieces > pipes.free or line.pumped and not pipes.free_pumps
        ui.text(tr("pipe_way", line.long, line.pieces, pipes.free, tr("pipe_climbs" if line.pumped else "pipe_falls"), pipes.free_pumps), color="#E8A33D" if short else None)

    def draw_ground_help(self, ui, tr, town):
        """How far the road or the terrace is, and what lies under the pointer."""
        road, soil = town.road, town.soil
        if self.placing == ROAD:
            text = tr("road_state", road.metres, PIECE * len(PIECES), road.firm_metres, PIECE * len(SOFT))
        else:
            text = tr("soil_state", soil.area, ACRE * len(SPOTS), 100 - soil.removed) if soil.known else tr("soil_help")
        ui.text(text + (growing(tr, town, *self.aim) if self.aim else ""))

    def altitude(self, cell):
        terrain = self.world.terrain
        return terrain.height(*((v + .5) * terrain.cell_m for v in cell))

    def publish(self, ui):
        clock, camera = self.world.clock, self.seen_by
        hovered, selected = self.hovered or (-1, -1), self.selected or (-1, -1)
        town, (kind, number) = self.world.settlement, self.chosen or (None, -1)
        values = (clock.tick, clock.minutes, int(clock.paused), clock.speed, clock.day_seconds, *hovered, *selected,
                  self.altitude(self.selected) if self.selected else 0, self.renderer.uploads, camera.eye[1], camera.distance,
                  LEVELS.index(self.quality.level), self.rate.fps, town.left,
                  sum(item.kg for item in town.items if item.marked and item.loose), town.carried, town.yard.total, int(self.collecting),
                  *(number if kind == wanted else -1 for wanted in ("agent", "item", "ruin")),
                  sum(town.holding), sum(item.kg for item in town.items if item.marked and item.ruin is not None),
                  VIEWS.index(self.visit.view), -1 if self.visit.followed is None else self.visit.followed,
                  sum(town.nature.seeds.values()), len(town.spots), town.nature.trees, 100 * town.nature.living, max(0., terrain_water(self.world)),
                  len(town.yard.sites), sum(place.built for place in town.yard.places[1:]), town.yard.capacity, town.yard.barrows,
                  sum(len(shop.orders) for shop in town.yard.workshops), sum(place.held.get("board", 0) for place in town.yard.places),
                  len(town.terrain.basins), sum(basin.volume for basin in town.terrain.basins), town.yard.count("bucket"), int(town.rain),
                  ("", "store", "craft_shop", "missions", "inhabitants", "knowledge", "market").index(self.windows[self.opened.kind].title if self.opened else ""),
                  sum(line.done for line in town.pipes.lines), 1000 * town.watering.barrels.volume,
                  1000 * town.drinking.cask, 1000 * town.drinking.media,
                  1000 * sum(tank.volume for tank in town.yard.tanks), len(town.yard.sheets),
                  self.world.missions.done, len(self.world.missions.reached),
                  len(town.agents), town.arrivals.beds, len(town.learned.known), sum(place.improved for place in town.yard.places),
                  len(town.yard.gardens), town.meals.portions, town.meals.raw,
                  town.road.metres, town.road.firm_metres, town.trade.credits, town.records["exchanges"],
                  town.soil.area, 100 - town.soil.removed, town.records["treated"], len(town.animals.present), sum(map(town.animals.number, KINDS)))
        for name, value in zip(CHANNELS, values):
            ui.shared["mendlands_" + name] = value
