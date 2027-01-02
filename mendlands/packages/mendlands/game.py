"""The game in its Script widget: inputs, clock, scene and texts of a frame."""
from dataclasses import replace
import math
import time

from .animals import KINDS
from .basins import RADIUS
from .belts import FROM, METAL, Belt
from .camera import Camera
from .clock import DAY_LENGTHS, DEFAULT_DAY, MINUTES_PER_TICK, SPEEDS
from .contracts_window import ContractsWindow
from .commands_window import Commands, CommandsWindow
from .film import Film, mission, story
from .flight import DoubleClick
from .hoist import GANTRY, HIGH as BEAM, TIP
from .hoist_window import HoistWindow
from .journal_window import JournalWindow
from .knowledge_window import KnowledgeWindow
from .lake import SOURCE
from .land import LANDS, PIECE, here
from .machines import WIDE as MOUND_WIDE
from .reserve import RADIUS as ROCK_WIDE
from .market_window import MarketWindow
from .missions_window import STUCK, Guide, MissionsWindow
from .model import World
from .mountain import TILE
from .nature_view import NatureView
from .papers_window import PapersWindow
from .photos import HIGH as TALL, WIDE as LONG, Frame, PhotoCamera, Photos
from .pipes import SAME
from .places import PLANS
from .pollution import ACRE
from .pond import depth, near_pond
from .priorities_window import PrioritiesWindow
from .quality import LEVELS, SAVE_KEY, Quality
from .rate import SAVE_KEY as RATE_KEY, FrameRate
from .render import Renderer
from .saving import EVERY, Saving
from .shelter_window import ShelterWindow
from .shop_window import ShopWindow
from .sky import Weather, light
from .sounds import SAVE_KEY as SOUND_KEY, Sounds
from .slopes import AREA
from .store_window import StoreWindow
from .texts import translator
from .things import Things
from .toolbar import GOOD, HIGH, PALE, LINE, LOWER, SHORT, TEXT, WIDE, Panel, Toolbar
from .town_panel import BASIN, BELT, DITCHES, FORESTRY, GROUNDS, LAKE, MOUND, MOUNTAIN, PIPE, RIVER, ROAD, ROCK, SLOPES, STANDS, TRAIL, ZONES, amounts, describe, draw_town, growing
from .visit import VIEWS, Visit, draw_visit
from .window import SHARE

KEYS = ("left", "right", "up", "down", "w", "a", "s", "d", "z", "q", "e", "r", "t", "g", "f",
        "c", "x", "v", "b", "p", "n", "o", "h", "i", "m", "j", "k", "u", "y", "l", "ctrl", "shift", "pageup", "pagedown", "escape", "space", "1", "2", "3", "4", "5", "6", "7", "8", "f1")
DAY_KEY = "mendlands_day_choice"         # in ui.data, kept with the presentation; not the name of a channel
PAGES = "missions", "knowledge", "priorities", "journal", "papers", "tank", "contracts", "commands"       # windows which belong to no place
SCENE_HEIGHT = 594
PHOTO = 800.                # units of the width of a photograph beside the scene
PHOTO_WIDE, PHOTO_HIGH = .38, 200       # of a photograph, against the widget and in the units of a height
SCENE_SHAPE = .4854         # the same, against the width of the widget
BRUSH = 5.                  # metres around the pointer, to mark the waste
WOODCUT = 2.5               # the same to mark the plants to fell or whose seeds are collected
HOLE = 1.2                  # the same to show where a seed goes, and to take it back
URGENT = "parched", "hungry"      # alerts which cannot wait
TURNED, TILTED = 4., 2.4    # radians for a move of the mouse as wide as the scene
STILL = .006                # part of this width under which the mouse has not moved
PIPED = 1.                  # metres around a pipe where a click means it
EASY = .012                 # part of the distance of the eye within which a small thing is found by the pointer
CHANNELS = ("tick", "minutes", "paused", "speed", "day_seconds", "hover_x", "hover_z",
            "cell_x", "cell_z", "altitude", "uploads", "eye_y", "distance", "quality", "fps",
            "left", "marked", "carried", "stored", "collecting", "chosen_agent", "chosen_item", "chosen_ruin", "in_ruins", "ordered", "view", "followed", "seeds", "spots", "trees", "living", "water", "sites", "built", "capacity", "barrows", "orders", "boards", "basins", "basin_water", "buckets", "rain", "window", "pipes", "barrels", "drinking", "filter", "tower", "sheets", "missions", "goals", "people", "beds", "known", "improved", "gardens", "portions", "vegetables",
            "road", "firm", "credits", "exchanges", "surveyed", "risk", "treated", "species", "animals", "lake_quality", "lake_banks", "lake_good", "fish")


def terrain_water(world):
    """Metres of water in the middle of the pond."""
    return depth(world.terrain, *here.POND)


def register(ui):
    for name in CHANNELS:
        ui.register("mendlands_" + name, "out", kind="number")


class Message:
    """What is told to the player: a line about what is in the hand, chosen or under the pointer, and an alert."""

    def __init__(self):
        self.line, self.alert = None, ""

    def say(self, text, refused=False):
        self.line = text, SHORT if refused else TEXT


class Game:
    def __init__(self, played=False):
        """`played`: by somebody, who hears it and sees the lorry arrive. The probes do without."""
        self.played = played
        self.world = World()
        self.camera = Camera(*here.LOOK)     # the one above the ground
        self.visit = Visit()
        self.renderer = Renderer()
        self.quality = Quality()
        self.rate = FrameRate()
        self.weather = Weather()
        self.sounds, self.photos = Sounds(played), Photos()
        self.message = Message()    # that of the last frame, shown on the bar of this one
        self.framed = Frame()       # the photograph on show in a scene
        self.film = None            # the scene which is shown instead of the game
        self.due = None             # name of the mission whose scene waits for the player to be free
        self.things = Things()
        self.sounds.whereabouts = self.things.animals.whereabouts
        self.nature = NatureView()
        self.saving = Saving()
        self.bar, store = Toolbar(), StoreWindow()
        self.windows = {"depot": store, "storage": store, "craft_shop": ShopWindow(), "mechanic": ShopWindow(), "recycler": store, "quarters": ShelterWindow(), "missions": MissionsWindow(), "shelter": ShelterWindow(),
                        "knowledge": KnowledgeWindow(), "market": MarketWindow(), "priorities": PrioritiesWindow(), "journal": JournalWindow(), "papers": PapersWindow(), "contracts": ContractsWindow(), "hoist": HoistWindow(), "commands": CommandsWindow()}      # by kind of place
        self.guide = Guide()
        self.rising = None          # the chosen site: its window does not open by itself once it is built
        self.begun = False          # the saved game has been looked for
        self.asking = False         # whether to begin a new game
        self.wanted = LANDS[0]      # the land of this new game
        self.menu = False           # the player goes back to the title, see title.py
        self.collecting = False     # the pointer is the brush which marks the waste
        self.planting = None        # kind of the seed in the hand
        self.placing = None         # kind of the place to build
        self.belt_from = None       # the place where the conveyor in the hand begins
        self.points = []            # of the pipe which is being drawn, the first one in some water
        self.turn = math.pi         # of this place
        self.refused = None         # why the last one could not be planted, or the place cannot stand there
        self.chosen = None          # ("agent", "item", "ruin", "place" or a name of PAGES, number)
        self.held = None            # what was chosen at the last frame, and the place it was, see keep_chosen()
        self.hovered = self.selected = None
        self.aim = None
        self.left_down = False
        self.dragged = 0.           # how far the mouse has gone with its right button held, in widths of the scene
        self.double = DoubleClick()

    def draw(self, ui):
        if not self.begun:
            self.begun = True
            resumed = self.saving.resume(ui, self.camera)
            self.world, self.film = resumed or self.world, None if resumed or not self.played else Film(story().arrival())
            self.world.clock.paused = False
            self.photos.find(ui, self.world.journal.book)
        ui.capture_keys(keys=list(KEYS))
        dt = ui.dt()
        self.rate.frame(time.perf_counter())
        if self.film and self.draw_film(ui, translator(ui.lang), dt):
            return
        self.keep_chosen()
        self.draw_header(ui, translator(ui.lang))
        self.world.advance(dt)
        if self.guide.watch(self.world.missions, self.world.settlement, 0. if self.world.clock.paused else dt):
            done = self.guide.news[0] == "mission_done"
            if done:
                self.keep_mission(ui)
            self.sounds.sign(ui, "mission" if done else "moment")
            if done:
                self.due = self.guide.news[1].removeprefix("mission_")
        self.begin_scene()
        self.move_camera(ui, dt)
        camera = self.seen_by
        self.quality.watch(dt, ui.gpu_time())
        hovered = self.hovered
        brush = (BRUSH if self.collecting else WOODCUT if self.planting in FORESTRY else HOLE if self.planting else RADIUS if self.placing == BASIN else HOLE if self.placing in (PIPE, BELT) else ROCK_WIDE if self.placing == ROCK else MOUND_WIDE if self.placing == MOUND else 0) if self.aim else 0
        if brush:
            hovered = [v / self.world.terrain.cell_m for v in self.aim]
        self.things.planned = self.plan()
        self.things.laying = [*self.points, self.aim] if self.points and self.aim else self.points
        things = self.things.draws(ui, self.world, camera, self.chosen, dt, brush if self.collecting else 0, self.visit)
        things += self.nature.draws(ui, self.world.settlement, camera, self.quality.level, dt)
        self.point(ui, self.renderer.draw(ui, self.world.terrain, camera, self.quality.level,
                                          hovered, self.selected, SCENE_HEIGHT, things, brush, self.nature.mirror,
                                          self.sunlight(dt), self.quality.resolution.value))
        if self.world.clock.paused:
            self.draw_pause(ui, translator(ui.lang))
        opened = self.opened
        if opened:                  # its window lies over the right of the scene, and takes the pointer there
            ui.begin_overlay("window", width=SHARE, edge=1, pinned=True)
            if not self.windows[opened.kind].draw(ui, translator(ui.lang), self, opened, SCENE_SHAPE / SHARE):
                self.chosen = None
            ui.end_overlay()
        turning = self.visit.look(ui, not (self.collecting or self.planting or self.placing)) if self.visit.view else self.turn_view(ui)
        self.approach(turning or self.left_down)
        if ui.key("escape") or ui.key("6") and self.chosen == ("tank", 0):
            if self.busy or self.visit.view:
                self.clear()
            else:
                self.menu = True
        self.hoist(ui, dt)
        self.message = Message()
        self.explain(self.message, translator(ui.lang))
        self.sounds.engine = self.near_engine()
        if self.weather.rolls:
            self.weather.rolls = False
            self.sounds.play(ui, "thunder", .7)
        self.sounds.frame(ui, self.world.settlement, self.seen_by, self.hour, dt, self.world.clock.paused)
        self.photos.step(ui, self)
        self.saving.watch(ui, self.world, self.camera, dt, self.when(translator(ui.lang)))
        self.publish(ui)
        if self.menu:
            self.leave(ui)

    @property
    def busy(self):
        """Whether something is chosen or in the hand."""
        return bool(self.chosen or self.selected or self.planting or self.placing or self.collecting or self.points)

    def leave(self, ui):
        """Before the menu: the game is written at once, and makes no more noise."""
        if self.things.hoist.busy:
            self.things.hoist.stop(ui)
        self.photos.pause()
        self.sounds.hush(ui)
        self.saving.waited = EVERY
        self.saving.watch(ui, self.world, self.camera, 0., self.when(translator(ui.lang)))

    def plan(self):
        """The place in the hand where the pointer is, and whether it can stand there."""
        if not self.placing or not self.aim:
            return None
        if self.placing == BASIN:
            self.refused = self.world.settlement.refuses_basin(*self.aim)
            return None
        if self.placing == MOUND:
            self.refused = self.world.settlement.machines.refusal(*self.aim)
            return None
        if self.placing in (PIPE, ROCK, BELT, *GROUNDS):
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

    def draw_pause(self, ui, tr):
        """The word in the middle of the scene, which stays seen under it."""
        shift = 50 * SHARE if self.opened else 0.       # in the middle of what a window leaves
        ui.begin_canvas((0, 100), (0, 100 * SCENE_SHAPE), over=True)
        x, y = 50 - shift, 50 * SCENE_SHAPE
        ui.polygon([(x - 17, y - 5.5), (x + 17, y - 5.5), (x + 17, y + 6.5), (x - 17, y + 6.5)], "#11171AB0", "#FFC84A", 2)
        ui.label(tr("paused"), (x, y + 1.6), "#FFF6E2", 5., "center")
        ui.label(tr("paused_more"), (x, y - 3.2), "#C3CDCF", 1.1, "center")
        ui.end_canvas()

    def turn_view(self, ui):
        """From above: the right button turns and tilts the view while it is held. When the mouse has not moved, it puts away what is in the hand."""
        moves = ui.capture_mouse(button="right")
        if not moves:
            self.dragged = 0.
            return False
        dx, dy, _, held = moves
        self.dragged += abs(dx) + abs(dy)
        if self.dragged > STILL:
            self.camera.turn(TURNED * dx, -TILTED * dy)
        if not held:
            ui.capture_mouse(False)
            if self.dragged <= STILL:
                self.clear()
            self.dragged = 0.
        return False

    def keep_chosen(self):
        """The numbers of the places change when one of them goes away: go on with the one which was chosen, or with nothing."""
        places, before = self.world.settlement.yard.places, self.held
        self.held = None
        if self.chosen and self.chosen[0] == "place":
            place = places[self.chosen[1]] if self.chosen[1] < len(places) else None
            if before and before[0] == self.chosen and before[1] is not place:      # the same number, another place
                self.chosen, place = (("place", places.index(before[1])), before[1]) if before[1] in places else (None, None)
            self.held = self.chosen and (self.chosen, place)

    @property
    def opened(self):
        """The chosen place whose window is open, or what one of PAGES shows, or None."""
        kind, number = self.chosen or (None, 0)
        if kind in PAGES:
            return self.page(kind)
        place = self.world.settlement.yard.places[number] if kind == "place" else None
        if place is None or not place.built:
            self.rising = place
            return None
        return place if place.kind in self.windows and place is not self.rising else None

    def page(self, kind):
        """What the window of a name of PAGES shows."""
        town = self.world.settlement
        return {"missions": self.world.missions, "knowledge": town.learned, "priorities": town.priorities, "journal": self.world.journal, "papers": town.papers, "tank": town.hoist, "contracts": town.contracts, "commands": Commands}[kind]

    def open(self, place):
        """Choose a place, or nothing."""
        self.clear()
        if place:
            self.rising, self.chosen = None, ("place", self.world.settlement.yard.places.index(place))

    def open_page(self, kind):
        """Open a window of PAGES, or close it."""
        opened = self.chosen == (kind, 0)
        self.clear()
        self.windows["missions"].chosen = None
        self.chosen = None if opened else (kind, 0)

    @property
    def aside(self):
        """How far on the left a place is to be seen for a window not to hide it, see Camera.beside()."""
        return SHARE * math.tan(math.radians(self.camera.fov / 2)) / SCENE_SHAPE if self.opened else 0.

    def look_at(self, x, z):
        """Bring the eye to a place, from above or in flight."""
        if self.visit.view == "fly":
            self.visit.fly_to(self.world.terrain, x, z)
        else:
            self.camera.fly_to(x, z, self.aside)

    def begin_scene(self):
        """Show what the last mission has changed, once the player holds nothing; after the last of them, the end."""
        if not self.due or self.collecting or self.planting or self.placing or self.things.hoist.busy or self.visit.view:
            return
        name, self.due = self.due, None
        missions, journal = self.world.missions, self.world.journal
        everything = missions.done == missions.count
        self.film = Film(story().finale(self.world.settlement, self.photos.taken, journal.entries) if everything else mission(self.world.settlement, name), name)

    def draw_film(self, ui, tr, dt):
        """A frame of the scene which is shown. The game waits. False once it is over: the game is to be drawn."""
        film, terrain, town = self.film, self.world.terrain, self.world.settlement
        film.step(terrain, dt)
        if film.over:
            self.film, self.sounds.story = None, False
            return False
        shot, camera = film.shot, film.camera
        self.sounds.story = film.steps
        ended, hit = any(map(ui.key, ("space", "escape"))), None
        if shot.card or shot.picture:
            self.renderer.update_ground(ui, terrain, self.quality.level, camera.eye)     # the land gets ready meanwhile
            self.draw_plate(ui, film, tr)
        else:
            hit = self.draw_shot(ui, film, tr, dt)
        bar = self.bar
        Panel.lights = ()
        bar.begin(ui)
        bar.box(0, 0, WIDE, HIGH, "#000000")
        if not shot.card:
            bar.caption_lines(tr(shot.text), f"#F0F0EC{round(255 * film.fade):02X}")
        bar.text(tr("film_next" if film.steps else "film_skip"), WIDE, HIGH - 10, PALE, .72, "left")
        clicked = bar.clicked
        bar.end()
        pressed = bool(hit and hit[1][0])
        clicked |= pressed and not self.left_down
        self.left_down = pressed
        if not film.armed:          # the click which has begun the scene does not end it
            film.armed, clicked, ended = not (pressed or bar.down), False, False
        self.sounds.engine = self.lorry_engine(film)
        self.sounds.frame(ui, town, camera, self.hour if shot.hour is None else shot.hour, dt, True)
        if clicked and film.steps:
            film.skip()
        elif clicked or ended:
            self.film, self.sounds.story = None, False
        return True

    def lorry_engine(self, film):
        """How loud the truck of the arrival is, and where."""
        if not film.truck or film.truck[3] >= film.stop:
            return 0., self.sounds.engine[1]
        x, z, *_ = film.truck
        return .5, (x, self.world.terrain.ground(x, z) + 1, z)

    def draw_plate(self, ui, film, tr):
        """A shot without the land: its words on black, or a painted picture which slowly comes closer."""
        shot, high = film.shot, WIDE * SCENE_SHAPE
        ui.begin_canvas((0, WIDE), (0, high), height=SCENE_SHAPE, background="#000000")
        shade = f"{round(255 * film.fade):02X}"
        if shot.picture:
            wide = WIDE * (1.02 + .08 * film.part)
            ui.sprite(f"assets/vision_{shot.picture}.jpg", (WIDE / 2, high / 2), width=wide, height=wide * SCENE_SHAPE, opacity=film.fade)
        else:
            ui.label(tr(shot.text), (WIDE / 2, high / 2), "#F0E6D0" + shade, 2.1, "center")
        ui.end_canvas()

    def draw_shot(self, ui, film, tr, dt):
        """A shot of the land. Gives what the renderer does."""
        shot, camera, terrain, town = film.shot, film.camera, self.world.terrain, self.world.settlement
        mud = town.lake.mud
        if shot.mud is not None:        # the water becomes clear while one looks at it
            town.lake.mud = shot.mud + (mud - shot.mud) * film.part
        things = self.things.draws(ui, self.world, camera, None, dt, film=film) + self.nature.draws(ui, town, camera, self.quality.level, dt)
        town.lake.mud = mud
        photo = self.photos.taken.get(shot.photo)
        if photo:
            ui.begin_columns([.5, .5])
            self.draw_photo(ui, photo, tr("film_then", 1 + next(minutes for name, minutes, _ in self.world.journal.entries if name == shot.photo) // 1440))
            ui.next_column()
        hour = self.hour if shot.hour is None else shot.hour
        hit = self.renderer.draw(ui, terrain, camera, self.quality.level, None, None, SCENE_HEIGHT, things, 0, self.nature.mirror, light(hour, self.weather.update(0., dt)), self.quality.resolution.value)
        if photo:
            ui.end_columns()
        return hit

    def draw_photo(self, ui, photo, label):
        """A photograph as high as the scene beside it."""
        ui.begin_canvas((0, PHOTO), (0, PHOTO * 2 * SCENE_SHAPE), height=2 * SCENE_SHAPE, background="#1B2226")
        high, middle = PHOTO * TALL / LONG, PHOTO * SCENE_SHAPE
        self.framed.draw(ui, photo, (8, middle - high / 2 + 8), (PHOTO - 8, middle + high / 2 - 8))
        ui.label(label, (PHOTO / 2, middle - high / 2 - 24), TEXT, 1.1, "center")
        ui.end_canvas()

    def near_engine(self):
        """How loud the nearest engine is from the eye, and where it is."""
        town = self.world.settlement
        engines = [(.6, 110, engine.x, engine.z) for engine in (town.machines, town.machines.excavator) if engine.running]
        if (line := town.pipes.motored) and town.pipes.state(line) == "pipe_motor":
            engines.append((.3, 45, *line.pump[:2]))
        heard = 0., self.sounds.engine[1]
        for loud, far, x, z in () if self.world.clock.paused else engines:
            at = x, self.world.terrain.height(x, z), z
            heard = max(heard, (loud * max(0., 1 - math.dist(self.seen_by.eye, at) / far) ** 2, at), key=lambda sound: sound[0])
        return heard

    def hoist(self, ui, dt):
        """Go on with the old tank on its cable, as long as its window is open."""
        hoist, view, window = self.world.settlement.hoist, self.things.hoist, self.windows["hoist"]
        wanted, window.wanted = window.wanted, None
        if wanted == "stop" or view.busy and self.chosen != ("tank", 0):
            view.stop(ui)
        elif wanted:
            view.begin(ui, hoist, wanted)
        if not view.busy:
            return
        done = view.advance(ui, hoist, dt, window.pull, window.brake)
        above = TIP[0], self.world.terrain.height(*GANTRY[:2]) + BEAM, TIP[1]
        if window.pull and view.due_creak():
            self.sounds.play_at(ui, "rope", .35, self.seen_by, above)
        if done:
            view.stop(ui)
            self.sounds.play_at(ui, "hammer_1", .8, self.seen_by, above)
            hoist.succeed() if done == "up" else hoist.fail()

    def stand(self, x, z, away, yaw, pitch):
        """Look from the point of view of a photograph."""
        while self.visit.view:
            self.visit.next_view(self.world.settlement, self.camera, None)
        camera = PhotoCamera(self.world.terrain, x, z, away, yaw, pitch)
        for name in ("x", "y", "z", "yaw", "pitch", "distance", "wanted"):
            setattr(self.camera, name, getattr(camera, name))
        self.camera.x, self.camera.z = self.camera.beside(x, z, away, self.aside)
        self.camera.approach = None

    def prepare(self, ui, camera):
        """What a photograph from this eye takes: the elements of the scene. More of them come from a frame to the next."""
        level = replace(self.quality.level, close=False)        # without the mirror of the pond
        return self.things.draws(ui, self.world, camera, None, 0.) + self.nature.draws(ui, self.world.settlement, camera, level, 0.)

    def photograph(self, ui, camera, name):
        """A small picture of the scene, by day."""
        self.renderer.photograph(ui, self.world.terrain, camera, self.quality.level, self.prepare(ui, camera), light(min(17.5, max(7.5, self.hour))), name, PHOTO_WIDE, PHOTO_HIGH)

    def follow(self, agent):
        """Choose somebody and look at them."""
        self.clear()
        self.chosen = "agent", agent.id
        self.camera.x, self.camera.z, self.camera.approach = agent.x, agent.z, None
        if self.visit.view == "fly":
            self.visit.fly_to(self.world.terrain, agent.x, agent.z)
        elif self.visit.view:
            self.visit.follow(self.world.settlement, agent.id)

    def sunlight(self, dt):
        """Direction which holds the hour and the weather, or a flash of lightning."""
        town = self.world.settlement
        if self.weather.flash(town.weather.thunder and not self.world.clock.paused, dt):
            return light()
        return light(self.hour, self.weather.update(1 + town.storm if town.storm else float(town.rain), dt))

    @property
    def hour(self):
        """Hour of the day, with the part of a tick which has gone by."""
        clock = self.world.clock
        return (clock.minutes + MINUTES_PER_TICK * min(1., clock.pending_ticks)) / 60 % 24

    @property
    def seen_by(self):
        """The camera of the picture."""
        return self.visit.camera if self.visit.view else self.camera

    def keep_mission(self, ui):
        """The game as it is when a mission ends stays among the saved ones, under its name; it goes on in another version."""
        tr = translator(ui.lang)
        self.saving.keep(ui, self.world, self.camera, f"{self.when(tr)} · {tr(self.guide.news[1])}")

    def when(self, tr):
        day, minute = divmod(self.world.clock.minutes, 1440)
        return tr("when", day + 1, *divmod(minute, 60)) + self.sky(tr)

    def sky(self, tr):
        """The weather in a word, or nothing on a fair day."""
        weather, town = self.world.settlement.weather, self.world.settlement
        return tr("sandy" if weather.storm else "thundery" if weather.thunder else "raining") if weather.storm or town.rain else tr("droughty") if weather.dry else ""

    def restart(self, land=None):
        """A new game, on this land or on another one. The former one stays among the saved versions."""
        self.enter(World(land or self.world.land))
        self.camera = Camera(*here.LOOK)
        self.photos.forget()
        self.saving.begin(self.world.clock.tick)
        self.film = Film(story().arrival()) if self.played else None

    def enter(self, world):
        """Another world takes the place of this one."""
        self.world, self.visit, self.guide = world, Visit(), Guide()
        self.things.hoist.way = None
        self.things.forget()
        self.renderer.measured = None
        self.world.clock.paused = False     # nobody expects a game which does not move
        self.clear()
        self.begun, self.film, self.due = True, None, None

    def load(self, ui, version, newest, land):
        """Go on with a saved game. False when it cannot be read."""
        camera = Camera(*here.LOOK)
        world = self.saving.open(ui, version, camera, newest, land)
        if world:
            self.camera = camera
            self.enter(world)
            self.photos.find(ui, world.journal.book)
        return bool(world)

    def ask(self, ui, tr):
        """The question before a new game, as long as it has no answer."""
        if not self.asking:
            return
        answer = ui.message_box(tr("new_game"), tr("new_game_sure", tr("land_" + self.wanted)), (tr("new_game_yes"), tr("new_game_no")), fixed=True)
        if answer:
            self.asking = False
            if answer == tr("new_game_yes"):
                self.restart(self.wanted)

    def draw_header(self, ui, tr):
        clock, bar, quality = self.world.clock, self.bar, self.quality
        bar.begin(ui)
        opening = self.world.opening
        opening.watch(self)
        Panel.lights = opening.lights(self)
        if bar.add("speed", tr("speed", clock.speed), "1–4", badge=f"×{clock.speed}"):      # as its keys, it puts an end to a pause
            clock.speed, clock.paused = SPEEDS[(SPEEDS.index(clock.speed) + 1) % len(SPEEDS)], False
        if ui.key("space"):
            clock.paused = not clock.paused
        for key, speed in enumerate(SPEEDS, 1):
            if ui.key(str(key)):
                clock.speed, clock.paused = speed, False
        saved = ui.data.get(DAY_KEY)
        clock.day_seconds = saved if saved in DAY_LENGTHS else DEFAULT_DAY
        if bar.add("day", tr("day", clock.day_seconds // 60), "T", badge=f"{clock.day_seconds // 60} min"):
            following = (DAY_LENGTHS.index(clock.day_seconds) + 1) % len(DAY_LENGTHS)
            clock.day_seconds = ui.data[DAY_KEY] = DAY_LENGTHS[following]
        quality.choose(ui.data.get(SAVE_KEY))
        shown = tr(quality.level.name)
        if bar.add("quality", tr("quality", tr("auto", shown) if quality.choice == "auto" else shown), "G"):
            ui.data[SAVE_KEY] = quality.following()
        self.sounds.choose(ui.data.get(SOUND_KEY))
        draw_visit(self, bar, tr)
        if bar.add("menu", tr("menu")):
            self.menu = True
        bar.gap()
        draw_town(self, bar, tr)
        if self.placing:            # the buildings take the room of the last buttons
            if ui.key("f1"):
                self.open_page("commands")
        else:
            self.draw_last_buttons(ui, bar, tr)
        town = self.world.settlement
        if ui.key("f"):
            ui.data[RATE_KEY] = not ui.data.get(RATE_KEY)
        last = ((tr("rate", self.rate.fps, self.rate.worst) + (tr("card", card) if (card := ui.gpu_time()) else ""), PALE) if ui.data.get(RATE_KEY)
                else (tr("trees", town.nature.trees, 100 * town.nature.living), GOOD))
        bar.figures((self.when(tr) + tr("meals", int(town.meals.portions)), SHORT if town.meals.low else TEXT), (tr("depot", town.yard.total, town.yard.capacity, town.left), TEXT), last, self.guide.line(tr, self.world.missions))
        self.show_message(bar, tr, opening)
        if opening.current and not self.urgent and bar.advice(tr("open_step", tr("open_wait") if opening.waits(self) else tr("open_" + opening.current.name)), tr("open_leave")):
            opening.leave()
        bar.end()

    def draw_last_buttons(self, ui, bar, tr):
        """The sound, then the window of the commands."""
        if bar.add("sound_off" if self.sounds.choice == "off" else "sound", tr("sound", tr("sound_" + self.sounds.choice)), dim=self.sounds.choice == "low"):
            ui.data[SOUND_KEY] = self.sounds.following()
        if bar.add("commands", tr("commands"), "F1", on=self.opened is Commands) or ui.key("f1"):
            self.open_page("commands")

    @property
    def urgent(self):
        """Whether an alert goes before the lesson."""
        return bool(self.message.alert) and self.world.settlement.reason in URGENT

    def show_message(self, bar, tr, opening):
        """Both lines under the buttons: the alert, unless the lesson takes its place, then what is explained."""
        if self.message.alert and (self.urgent or not opening.current):
            bar.message(self.message.alert, SHORT, LINE)
        if self.message.line:
            bar.message(*self.message.line, LOWER)

    def clear(self):
        self.selected = self.chosen = self.planting = self.placing = self.refused = None
        self.collecting, self.points, self.belt_from = False, [], None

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
        the right button clears everything, see turn_view() from above."""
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
        elif self.planting in FORESTRY:
            if left and self.aim:
                self.world.settlement.forest.mark(self.planting, before if self.left_down and before else self.aim, self.aim, WOODCUT, not ui.key_down("ctrl"))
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
        elif self.placing == BELT:
            if left and self.aim and not self.left_down:
                self.draw_belt(self.aim)
        elif self.placing == MOUND:
            if left and self.aim and not self.left_down:
                self.refused = self.world.settlement.machines.dump_at(self.aim)
                if not self.refused:
                    self.placing, self.chosen = None, ("machine", 0)
        elif self.placing == ROCK:
            if left and self.aim and not self.left_down:
                self.refused = self.world.settlement.reserve.choose(None if ui.key_down("ctrl") else self.aim)
        elif self.placing in GROUNDS:       # ordered as a whole, with their button; a zone is then chosen by itself
            if self.placing == ZONES and left and self.aim and not self.left_down and (zone := self.zone_there()):
                self.placing, self.chosen = None, zone
        elif self.placing:
            if left and self.aim and not self.left_down:
                town = self.world.settlement
                self.refused = town.build(self.placing, *self.aim, self.turn)
                if not self.refused:
                    self.placing, self.chosen = None, ("place", len(town.yard.places) - 1)
        elif left and not self.left_down:
            self.chosen, self.rising = seen or self.nearest() or self.pipe_there() or self.zone_there(), None
            if self.chosen and self.chosen[0] == "place" and self.world.settlement.yard.places[self.chosen[1]].kind == "gantry":
                self.chosen = "tank", 0
            if self.aim and near_pond(*self.aim):
                self.world.settlement.records["water_found"] = 1
            if self.aim:
                self.world.settlement.habitat.find(*self.aim)
                self.world.settlement.ditches.find(*self.aim)
            self.selected = None if self.chosen or self.visit.view else self.hovered
        if right and self.visit.view:
            self.clear()
        if self.visit.view:         # no cell under the pointer on foot
            self.hovered = None
        self.left_down = left

    def draw_belt(self, point):
        """A click on the place a conveyor leaves from, then on the one it leads to."""
        belts = self.world.settlement.belts
        place, self.refused = belts.place(*point), None
        if not self.belt_from:
            if place and place.kind in FROM:
                self.belt_from = place
            else:
                self.refused = "belt_source"
            return
        self.refused = belts.lay(self.belt_from, place)
        if not self.refused:
            self.belt_from = None

    def explain_belt(self, message, tr):
        """How to lay a conveyor, or what the one in the hand takes."""
        belts = self.world.settlement.belts
        if self.belt_from not in self.world.settlement.yard.places:
            self.belt_from = None
        over = belts.place(*self.aim) if self.belt_from and self.aim else None
        if over and over is not self.belt_from:
            refused, belt = belts.refusal(self.belt_from, over), Belt(self.belt_from, over)
            message.say(tr(refused) if refused else tr("belt_way", belt.long, METAL * belt.pieces), bool(refused))
        elif self.belt_from:
            message.say(tr(self.refused) if self.refused else tr("belt_to", tr(self.belt_from.kind)), bool(self.refused))
        else:
            message.say(tr(self.refused or "belt_help"), bool(self.refused))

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

    def pipe_there(self):
        """The pipe under the pointer, or None."""
        pipes = self.world.settlement.pipes
        line = self.aim and pipes.near(*self.aim, PIPED)
        return ("pipe", pipes.lines.index(line)) if line else None

    def zone_there(self):
        """The closed zone under the pointer, or None."""
        zones = self.world.settlement.zones
        number = zones.near(*self.aim) if self.aim else None
        return None if number is None or zones.states[number] == "open" else ("zone", number)

    def explain(self, message, tr):
        """Tell what is in the hand, chosen or under the pointer, then what goes wrong."""
        terrain, town = self.world.terrain, self.world.settlement
        cell = self.selected or self.hovered
        if self.chosen and self.chosen[0] == "item" and town.items[self.chosen[1]].gone:
            self.chosen = None
        if self.chosen and self.chosen[0] == "pipe" and self.chosen[1] >= len(town.pipes.lines):
            self.chosen = None
        if self.chosen and self.chosen[0] == "belt" and self.chosen[1] >= len(town.belts.lines):
            self.chosen = None
        if self.chosen and self.chosen[0] == "zone" and town.zones.states[self.chosen[1]] == "open":
            self.chosen = None
        if self.chosen and self.chosen[0] == "ruin" and town.whole[self.chosen[1]] and not town.holding[self.chosen[1]]:
            self.chosen = None
        if self.collecting:
            message.say(tr("brush"))
        elif self.planting in FORESTRY:
            message.say(tr(self.planting + "_help", town.forest.total(self.planting)))
        elif self.planting:
            message.say(tr(self.refused or "plant_help"), bool(self.refused))
        elif self.placing == BASIN:
            message.say(tr("to_dig", tr(self.refused or "dig_help"), 1000 * town.watering.barrels.volume), bool(self.refused))
        elif self.placing == PIPE:
            self.explain_pipe(message, tr, town.pipes)
        elif self.placing == BELT:
            self.explain_belt(message, tr)
        elif self.placing == MOUND:
            message.say(tr(self.refused or "mound_help"), bool(self.refused))
        elif self.placing == ROCK:
            message.say(tr(self.refused) if self.refused else tr("reserve_help", town.reserve.rock(self.aim) if self.aim else 0, town.reserve.area), bool(self.refused))
        elif self.placing in GROUNDS:
            self.explain_ground(message, tr, town)
        elif self.placing:
            message.say(tr("to_build", tr(self.placing), amounts(tr, PLANS[self.placing].cost), tr(self.refused or ("sheet_help" if self.placing == "rain_sheet" else "place_help"))), bool(self.refused))
        elif self.chosen:
            message.say(describe(tr, town, self.chosen))
        elif cell:
            message.say(tr("cell", *cell, self.altitude(cell), 100 * terrain.slope(cell))
                    + growing(tr, town, *((v + .5) * terrain.cell_m for v in cell)))
        elif self.visit.view and self.visit.view != "fly" and not self.visit.captured:
            message.say(tr("on_foot"))
        goal = self.world.missions.goal
        if town.reason:
            scarce = town.yard.scarce if town.reason == "wanting" else ()
            message.alert = tr("wanting_for", ", ".join(map(tr, scarce))) if scarce else tr(town.reason)
        elif self.saving.failed:
            message.alert = tr("not_saved")
        elif goal and self.guide.still > STUCK:
            message.alert = tr("hint_" + goal.name)

    def explain_pipe(self, message, tr, pipes):
        """What the pipe in the hand takes, or how to begin one."""
        points = self.things.laying
        if len(points) < 2 or math.dist(*points[-2:]) < .1:
            message.say(tr("to_lay", tr(self.refused or "pipe_help"), pipes.free, pipes.free_pumps), bool(self.refused))
            return
        line = pipes.drawn(points, pipes.vessel(*points[-1]))
        short = line.pieces > pipes.free or line.pumped and not pipes.free_pumps
        message.say(tr("pipe_way", line.long, line.pieces, pipes.free, tr("pipe_climbs" if line.pumped else "pipe_falls"), pipes.free_pumps), short)

    def explain_ground(self, message, tr, town):
        """How far the road, the slopes, the terrace or the lake is, and what lies under the pointer."""
        road, soil, lake, slopes = town.road, town.soil, town.lake, town.slopes
        if self.placing == MOUNTAIN:
            mountain = town.mountain
            text = tr("mountain_state", mountain.left, mountain.gone, TILE * TILE * sum(map(mountain.free, range(len(mountain.tiles)))), mountain.area) if mountain.ordered or mountain.known else tr("mountain_help")
        elif self.placing == DITCHES:
            ditches = town.ditches
            text = tr("ditches_state", ditches.held, len(ditches.ways), len(ditches.firm), len(ditches.spots), ditches.calm)
        elif self.placing == ZONES:
            zones = town.zones
            text = tr("zones_state", zones.known, len(here.ZONES), zones.opened, len(zones.fenced)) if zones.ordered or zones.known else tr("zones_help")
        elif self.placing == TRAIL:
            text = tr("trail_state", town.trail.metres, PIECE * len(town.trail.spots))
        elif self.placing == RIVER:
            river = town.river
            text = tr("river_state", len(river.known), len(here.GAUGES), river.flow, river.taken, river.left, river.steady) if river.runs else tr("river_help", len(river.known), len(here.GAUGES))
        elif self.placing == STANDS:
            stands = town.stands
            text = tr("stands_state", len(stands.known), len(here.WILD), ", ".join(tr("amount_of", tr(crop), lots) for crop, lots in town.cereals.lots.items()), 100 * stands.least) if stands.ordered or stands.known else tr("stands_help")
        elif self.placing == ROAD:
            text = tr("road_state", road.metres, PIECE * len(here.ROAD_PIECES), road.firm_metres, PIECE * len(here.ROAD_SOFT))
        elif self.placing == SLOPES:
            text = tr("slopes_state", slopes.studied, len(here.SLOPES), slopes.area, AREA * slopes.steep, slopes.less)
        elif self.placing == LAKE:
            text = tr("lake_state", len(lake.opened), SOURCE, len(lake.firm), len(here.OUTLET), lake.held, 100 * lake.quality) if lake.ordered or lake.opened else tr("lake_help")
        else:
            text = tr("soil_state", soil.area, ACRE * len(here.SOILED_SPOTS), 100 - soil.removed) if soil.known else tr("soil_help")
        message.say(text + (growing(tr, town, *self.aim) if self.aim else ""))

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
                  ("", "store", "craft_shop", "missions", "inhabitants", "knowledge", "market", "priorities", "journal", "papers", "old_tank", "commands", "contracts").index(self.windows[self.opened.kind].title if self.opened else ""),
                  sum(line.done for line in town.pipes.lines), 1000 * town.watering.barrels.volume,
                  1000 * town.drinking.cask, 1000 * town.drinking.media,
                  1000 * sum(tank.volume for tank in town.yard.tanks), len(town.yard.sheets),
                  self.world.missions.done, len(self.world.missions.reached),
                  len(town.agents), town.arrivals.beds, len(town.learned.known), sum(place.improved for place in town.yard.places),
                  len(town.yard.gardens), town.meals.portions, town.meals.raw,
                  town.road.metres, town.road.firm_metres, town.trade.credits, town.records["exchanges"],
                  town.soil.area, 100 - town.soil.removed, town.records["treated"], len(town.animals.present), sum(map(town.animals.number, KINDS)), 100 * town.lake.quality, town.lake.held, town.lake.good, town.animals.number("fish"))
        for name, value in zip(CHANNELS, values):
            ui.shared["mendlands_" + name] = value
