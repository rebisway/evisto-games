"""The scenes of the game: the story of the land and the truck which brings the founders, a look at what each mission has changed, and the last one, which sets
the first photographs against the same places today. A click ends any of them,
or goes to the next shot of the first one, which Escape ends."""
from dataclasses import dataclass
from importlib import import_module
import math
from types import SimpleNamespace

from .agents import Agent
from .journal import camp_view, grove, lake_view, place_of
from .land import here
from .photos import PhotoCamera
from .terrain import smooth

STOP = 22.                  # metres of the road the truck does, up to the stones at the edge of the map
OFF = 3.                    # metres on its side where the founders get off


@dataclass(frozen=True)
class Shot:
    seconds: float
    start: tuple            # x, z, metres, direction and slope in degrees, as the photographs
    end: tuple
    text: str               # name of the caption
    hour: float = None      # that of the picture, else the one of the game
    photo: str = None       # name of the moment whose photograph stands beside
    truck: tuple = None     # part of its way at the beginning and at the end of the shot
    mud: float = None       # how muddy the lake is at the beginning of the shot
    card: bool = False      # the caption alone, on black
    picture: str = None     # a painted picture in place of the land, see tools/make_vision.py


def near(view, turn=14., closer=.8, slope=0.):
    """The same view a little further on its way."""
    x, z, away, yaw, pitch = view
    return x, z, away * closer, yaw + turn, pitch + slope


def arrival():
    """What became of the land, what is left of it, then the three who come. It ends where the game begins."""
    road = here.ROAD_WAY[0][0] - 8, here.ROAD_WAY[0][1]
    return [Shot(6, (215, 250, 330, 20, 24), (215, 250, 330, 20, 24), "story_earth", card=True),
            Shot(10, (230, 260, 360, 10, 26), (200, 225, 260, 32, 19), "story_centuries", 18.6),
            Shot(9, (124, 52, 15, 60, 7), (130, 52, 20, 96, 11), "story_forests", 17.2),
            Shot(13, (194, 316, 95, 150, 9), (194, 306, 70, 196, 13), "story_ground", 18.2),
            Shot(10, (400, 206, 62, 300, 14), (396, 200, 46, 342, 10), "story_plants", 17.6),
            Shot(10, (92, 122, 17, 40, 13), (94, 119, 11, 350, 9), "story_waste", 17.),
            Shot(5, (here.POND[0], here.POND[1], 60, 20, 12), (here.POND[0], here.POND[1], 60, 20, 12), "story_alive", card=True),
            Shot(12, (here.SPRING[0], here.SPRING[1], 9, 170, 9), (here.SPRING[0], here.SPRING[1] + 5, 24, 206, 15), "story_seeds", 6.6),
            Shot(9, (*road, 24, 120, 10), (road[0] + 4, road[1], 17, 82, 9), "story_arrival", 7., truck=(0., 1.)),
            Shot(10, (road[0] + 6, road[1] - 1, 12, 250, 8), (road[0] + 8, road[1] - 2, 9, 275, 9), "story_tools", 7.4, truck=(1., 1.)),
            Shot(11, (*here.FIRE, 20, 70, 11), (*here.FIRE, 34, 30, 17), "story_work", 8.),
            Shot(8, here.POND + (60, 20, 12), here.POND + (60, 20, 12), "story_nature", picture="wood"),
            Shot(8, here.POND + (60, 20, 12), here.POND + (60, 20, 12), "story_people", picture="camp"),
            Shot(10, (202, 207, 60, 215, 12), (202, 212, 44, 175, 9), "story_temptation", 18.7),
            Shot(6, (*here.FIRE, 26, 120, 9), (*here.FIRE, 18, 100, 9), "story_choices", 20.5),
            Shot(9, (*here.FIRE, 30, 60, 14), (66., 98., 300, 35, 38), "story_begins", 8.)]


def mission_views(town, name):
    """What a mission has changed: (first view, second one)."""
    camp = town.yard.places
    first = {"first_camp": (88., 108., 40., 35., 24.), "recover": place_of("craft_shop")(town), "road": (here.ROAD_WAY[1][0], here.ROAD_WAY[1][1], 34., 70., 14.), "pump": place_of("water_tower")(town) if any(place.kind == "water_tower" for place in camp) else (52., 80., 20., 40., 16.),
             "soiled": (*here.SOILED, 40., 25., 26.), "machines": (town.machines.x, town.machines.z, 15., 215., 12.), "lake": lake_view(), "feed": place_of("garden", 18., 20.)(town),
             "life": grove(town), "free": camp_view()}[name]
    second = {"road": (here.ROAD_PIECES[12][0], here.ROAD_PIECES[12][1], 30., 110., 12.), "lake": (here.OUTFLOW[0], here.OUTFLOW[1] + 6, 26., 205., 10.), "feed": (*here.FIRE, 22., 40., 15.), "life": (*here.POND, 60., 50., 14.), "machines": (176., 128., 40., 215., 12.),
              "free": (150., 90., 150., 40., 22.)}.get(name, near(first, 70., 1.3))
    return first, second


def mission(town, name):
    first, second = story().mission_views(town, name)
    return [Shot(5, first, near(first), "mission_" + name, 10.5), Shot(5, second, near(second, -12.), "film_" + name, 10.5)]


def finale(town, photos, entries):
    """The dusty beginning against what has become of it, then the lake, the wood and the people."""
    views = {name: tuple(view) for name, _, view in entries}
    pairs = [name for name in ("arrival", "dry_hollow", "cleared", "sorting", "first_seed", "spring") if name in photos and name in views][:4]
    shots = [Shot(6, views[name], near(views[name], 5., .94), "film_then_now", 10., name) for name in pairs]
    wood = grove(town)
    return [Shot(7, (215, 250, 330, 20, 24), (190, 200, 240, 30, 20), "film_finale", 9.), *shots,
            Shot(7, (here.SPRING[0], here.SPRING[1] + 6, 26, 150, 16), (*here.POND, 46, 100, 18), "film_water", 10., mud=.95), Shot(6, wood, near(wood, 30., .7), "film_wood", 11.),
            Shot(8, (*here.FIRE, 16, 20, 11), (*here.FIRE, 30, 80, 14), "film_people", 18.7), Shot(9, (150, 100, 120, 40, 18), (190, 160, 330, 28, 26), "film_end", 19.3)]


QUARRY = SimpleNamespace(arrival=arrival, mission_views=mission_views, finale=finale)


def story():
    """What tells the land which is played: its opening scene, the views of its missions and its end."""
    return QUARRY if here.name == "quarry" else import_module(f".story_{here.name}", __package__)


class Film:
    def __init__(self, shots, name=""):
        self.shots, self.name = shots, name
        self.number, self.time = 0, 0.
        self.camera = None
        self.steps = any(shot.card for shot in shots)       # a click goes to the next shot
        self.armed = False          # the button which was held when it began has been let go
        self.founders = [Agent(n, "", 0., 0., state="visit") for n in range(len(here.BEDS))]
        for founder in self.founders:
            founder.moving = False

    @property
    def shot(self):
        return self.shots[self.number]

    @property
    def over(self):
        return self.number >= len(self.shots)

    @property
    def part(self):
        """How far the shot is, slowly at both ends."""
        return smooth(0., 1., self.time / self.shot.seconds)

    @property
    def fade(self):
        """How well the caption is seen, from 0 to 1."""
        return min(1., self.time / .8, max(0., (self.shot.seconds - self.time) / .5))

    def skip(self):
        """Go to the next shot."""
        self.number, self.time, self.camera = self.number + 1, 0., None

    def step(self, terrain, dt):
        """Go on, then put the camera in its place."""
        if self.over:               # the last shot was skipped
            return
        self.time += min(dt, .1)
        if self.time >= self.shot.seconds:
            self.skip()
            if self.over:
                return
        shot, part = self.shot, self.part
        if self.camera is None:
            self.camera = PhotoCamera(terrain, *shot.start)
            self.heights = terrain.ground(*shot.start[:2]), terrain.ground(*shot.end[:2])
        x, z, away, yaw, pitch = (a + (b - a) * part for a, b in zip(shot.start, shot.end))
        camera = self.camera
        camera.x, camera.z, camera.yaw, camera.pitch, camera.distance = x, z, math.radians(yaw), math.radians(pitch), away
        camera.y = self.heights[0] + (self.heights[1] - self.heights[0]) * part + 1
        a, _, b = camera.eye_from(-math.inf)
        camera.floor = terrain.ground(a, b) + 1.4

    # --- the truck of the arrival

    stop = STOP

    @property
    def truck(self):
        """(x, z, heading, metres it has rolled) or None."""
        if self.over or not self.shot.truck:
            return None
        first, last = self.shot.truck
        done = STOP * (first + (last - first) * (1 - (1 - min(1., self.time / (.85 * self.shot.seconds))) ** 2))
        (ax, az), (bx, bz) = here.ROAD_WAY[:2]
        long = math.dist((ax, az), (bx, bz))
        return ax - 27 + (bx - ax) * done / long, az + (bz - az) * done / long, math.atan2(bx - ax, bz - az), done

    def people(self):
        """[(somebody, x, z, heading)]: the founders beside the truck once it has stopped."""
        if not self.truck or self.shot.truck[0] < 1:
            return []
        x, z, heading, _ = self.truck
        s, c = math.sin(heading), math.cos(heading)
        return [(founder, x + ahead * s - OFF * aside * c, z + ahead * c + OFF * aside * s, turn)
                for founder, (ahead, aside, turn) in zip(self.founders, ((3.6, .9, 1.4), (1.4, .8, 1.0), (4.4, .2, .7), (2.5, 1.5, 1.2), (.4, 1.6, .9)))]
