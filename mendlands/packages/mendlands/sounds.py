"""What is heard: the wind alone at first, then the insects, the frogs and the birds which really live there, the works nearby and a little music.
The files come from tools/make_sounds.py."""
import math
from random import Random

from .chores import Build, Cook, Craft, Dig, Harvest, Pump, Sort, Sow, Till
from .groundwork import Work
from .land import here
from .machines import Repair, Search
from .planting import Spot
from .sky import night

FOLDER = "assets/sounds/"
CHOICES = "full", "low", "off"
GAIN = {"full": 1., "low": .4, "off": 0.}
SAVE_KEY = "mendlands_sound_choice"     # in ui.data, kept with the presentation
LOOPS = "wind", "rain", "water", "fire", "insects", "crickets", "engine", "story"
EASE = 1.6                  # part of the way to its new loudness a loop goes in a second
HEARD = 70.                 # metres from the eye of the works which are heard
NEAR = 60.                  # metres from the eye where the small animals are heard the loudest, and twice as far where they are not any more
MUSIC = {6: "morning", 18: "evening"}   # by hour
MUSIC_GAIN = .34
QUIET = 100.                # seconds from a piece to the next, whatever the speed of the game
VOICES = 4                  # works heard at once
SIDE = .8                   # the furthest to a side a sound goes: 1 would leave one ear without it
BEHIND = .35                # part of its loudness a sound right behind the eye loses
CLOSE = 1.5                 # metres from the eye under which a sound comes back to the middle
SWING = 8.                  # part of the way to its new side a loop goes in a second
PICKED, FAINT = 3, .4       # animals among which the one which is heard is taken, and the least of its loudness far away
LOOSE = .06                 # how much higher or lower a voice may be each time


def terrain_place(terrain, x, z):
    """(x, y, z) of a point of the ground."""
    return x, terrain.height(x, z), z


def strength(away, reach):
    """Loudness of what is at a distance, from 1 to 0."""
    return max(0., 1 - away / reach) ** 2


def heard_from(camera, at):
    """(pan, loudness) of a sound made at (x, y, z): its side in the picture, -1 on the left, and what it loses behind the eye."""
    x, y, z = (a - b for a, b in zip(at, camera.eye))
    away = math.hypot(x, y, z, CLOSE)
    sin, cos = math.sin(camera.yaw), math.cos(camera.yaw)
    return SIDE * (x * cos - z * sin) / away, 1 - BEHIND * max(0., -(x * sin + z * cos) / away)


def work_sound(agent):
    """(sound, how many of it, seconds between two) of somebody at work, or None."""
    chore = agent.item
    if agent.state != "work" or chore is None:
        return None
    if isinstance(chore, Pump):
        return "pump", 0, 1.5
    if isinstance(chore, (Dig, Till, Spot, Sow, Harvest, Work)):
        return "shovel", 2, 1.7
    if isinstance(chore, Search):
        return "clink", 2, 1.6
    if isinstance(chore, (Build, Craft, Repair)) and not chore.by_fire:
        return ("saw", 0, 1.9) if agent.tool == "saw" else ("hammer", 2, .8)
    if isinstance(chore, Sort) or getattr(chore, "loose", False):
        return "clink", 2, 1.3
    if getattr(chore, "ruin", None) is not None:
        return "hammer", 2, 1.1
    return None


class Sounds:
    def __init__(self, on=False):
        self.on = on                # the probes stay silent
        self.choice = "full"
        self.levels = dict.fromkeys(LOOPS, 0.)
        self.sides = dict.fromkeys(LOOPS, 0.)
        self.places = {}            # (x, y, z) of the loops which come from somewhere
        self.playing = {}           # loudness and side each loop was last given
        self.rng = Random(5)
        self.next = {}              # when each voice may be heard again
        self.time = 0.
        self.played = None          # (day, hour) of the last music
        self.quiet = 0.             # time before which there is no other one
        self.engine = 0., None      # loudness and place of the loader
        self.story = False          # the music of the first scene is heard
        self.whereabouts = lambda name, n: None     # place of an animal, see animals_view.py

    def choose(self, choice):
        self.choice = choice if choice in CHOICES else "full"

    def following(self):
        return CHOICES[(CHOICES.index(self.choice) + 1) % len(CHOICES)]

    @property
    def gain(self):
        return GAIN[self.choice] if self.on else 0.

    def sign(self, ui, name):
        """A sound of the game itself."""
        self.play(ui, name, .5)

    def play(self, ui, name, volume, pan=0., pitch=1.):
        if self.gain and volume > .01:
            ui.sound(f"{FOLDER}{name}.wav", volume=min(1., volume * self.gain), pan=pan, pitch=pitch)

    def play_at(self, ui, name, volume, camera, at):
        """A sound which comes from a place, never quite the same twice; from everywhere when `at` is None."""
        pan, loud = heard_from(camera, at) if at else (0., 1.)
        self.play(ui, name, volume * loud, pan, self.rng.uniform(1 - LOOSE, 1 + LOOSE))

    def hush(self, ui):
        """Silence, until the next frame of the game."""
        if self.playing:
            ui.stop_sound()
            self.playing.clear()
        self.levels = dict.fromkeys(LOOPS, 0.)

    def frame(self, ui, town, camera, hour, dt, paused):
        """What is heard from the eye now."""
        if not self.on:
            return
        self.time += dt
        if not self.gain:
            if self.playing:
                ui.stop_sound()
                self.playing.clear()
            return
        wanted = self.ambience(town, camera, hour)
        for name in LOOPS:
            pan, loud = heard_from(camera, self.places[name]) if name in self.places else (0., 1.)
            level = self.levels[name] = self.levels[name] + (wanted[name] * loud - self.levels[name]) * (1 - math.exp(-EASE * dt))
            side = self.sides[name] = self.sides[name] + (pan - self.sides[name]) * (1 - math.exp(-SWING * dt))
            heard, file = (round(level * self.gain, 2), round(side, 2)), f"{FOLDER}{name}.wav"
            if not heard[0]:
                if self.playing.pop(name, None):
                    ui.stop_sound(file)
            elif heard != self.playing.get(name):
                self.playing[name] = heard
                ui.sound(file, volume=heard[0], loop=True, pan=heard[1])
        if not paused:
            for name, volume, at in self.voices(town, camera, hour):
                self.play_at(ui, name, volume, camera, at)
            self.music(ui, town)

    @staticmethod
    def stream(eye):
        """Where the water of the outlet is heard: where it falls, or the nearest point of an open stream."""
        return min((point[:2] for point in here.OUTLET), key=lambda point: math.dist(point, (eye[0], eye[2]))) if here.BROOK else here.OUTFLOW

    def ambience(self, town, camera, hour):
        """{loop: loudness from 0 to 1}. Those which come from somewhere have their place in `places`."""
        eye, terrain, animals = camera.eye, town.terrain, town.animals
        x, z = camera.target[0], camera.target[2]
        dark, high = night(hour), max(0., eye[1] - terrain.ground(eye[0], eye[2]))
        near = max(0., min(1., 2 - math.dist(eye, camera.target) / NEAR)) if town.nature.trees or animals.present else 0.
        alive = near * min(1., 2.5 * terrain.alive(min(terrain.size_m - 3, max(0., x)), min(terrain.size_m - 3, max(0., z))))
        insects = alive * min(1., animals.number("insects") / 25)
        lake = town.lake
        streams = [(strength(math.dist(eye, at), reach), at) for on, at, reach in ((lake.runs, terrain_place(terrain, *here.SPRING), 45.), (lake.linked and lake.full, terrain_place(terrain, *self.stream(eye)), 90.)) if on]
        stream, spring = max(streams, default=(0., None))
        hearth, (engine, loader) = terrain_place(terrain, *here.FIRE), self.engine
        self.places = {name: at for name, at in (("water", spring), ("fire", hearth), ("engine", loader)) if at}
        storm = town.storm
        rain = float(town.rain)
        return {"wind": min(1., .22 + .30 * min(1., high / 150) - .10 * alive + .18 * rain + .6 * storm), "rain": .55 * rain,
                "water": .6 * stream, "fire": .55 * strength(math.dist(eye, hearth), 32.) * town.fire,
                "insects": .5 * insects * (1 - dark) * (1 - rain), "crickets": .5 * insects * dark * (1 - rain), "engine": engine, "story": .5 * self.story}

    def voices(self, town, camera, hour):
        """[(sound, loudness, place or None)] of what is heard once, at this frame."""
        found, eye, animals, terrain = [], camera.eye, town.animals, town.terrain
        dark, close = night(hour), max(0., min(1., 2 - math.dist(eye, camera.target) / (2 * NEAR)))
        dawn = 1 + 1.5 * (5 < hour < 9)
        for name, kind, count, every in (("bird", "birds", animals.number("birds") * (1 - dark) * dawn, 26.), ("frog", "frogs", animals.number("frogs") * (.35 + 1.3 * dark), 16.), ("owl", "birds", animals.number("birds") * (dark > .9), 500.),
                                   ("splash", "fish", animals.number("fish") * strength(math.dist(eye, (here.POND[0], 33., here.POND[1])), 90.), 90.)):
            if count and close and self.due(name, every / count):
                many = {"bird": 4, "frog": 2}.get(name, 0)
                at = self.nearby(kind, animals.number(kind), eye)
                far = FAINT + (1 - FAINT) * strength(math.dist(eye, at), 2 * HEARD) if at else 1.
                found.append((f"{name}_{self.rng.randint(1, many)}" if many else name, far * close * self.rng.uniform(.15, .45), at))
        workers = []
        for agent in town.agents:
            if sound := work_sound(agent):
                at = terrain_place(terrain, agent.x, agent.z)
                loud = strength(math.dist(eye, at), HEARD)
                if loud > .02:
                    workers.append((loud, agent.id, sound, at))
        for loud, number, (name, many, every), at in sorted(workers, reverse=True)[:VOICES]:
            if self.due(number, every, .12):
                found.append((f"{name}_{self.rng.randint(1, many)}" if many else name, .5 * loud * self.rng.uniform(.7, 1.), at))
        return found

    def nearby(self, kind, count, eye):
        """The place of an animal, the nearest of a few taken at random: the others are too far to be the one which is heard."""
        some = [self.whereabouts(kind, self.rng.randrange(count)) for _ in range(PICKED)] if count else []
        return min(filter(None, some), key=lambda at: math.dist(at, eye), default=None)

    def due(self, name, every, loose=.5):
        """Whether a voice is to be heard now; it then waits for about `every` seconds."""
        if self.time < self.next.get(name, 0.):
            return False
        first = name not in self.next
        self.next[name] = self.time + every * self.rng.uniform(1 - loose, 1 + loose)
        return not first

    def music(self, ui, town):
        """A piece at dawn, another one in the evening."""
        day, hour = divmod(town.minutes // 60, 24)
        if hour in MUSIC and self.played != (day, hour) and self.time > self.quiet:
            self.played, self.quiet = (day, hour), self.time + QUIET
            self.play(ui, MUSIC[hour], MUSIC_GAIN)
