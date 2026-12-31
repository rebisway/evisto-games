"""What is heard: the wind alone at first, then the insects, the frogs and the birds which really live there, the works nearby and a little music.
The files come from tools/make_sounds.py."""
import math
from random import Random

from .camp import FIRE
from .chores import Build, Cook, Craft, Dig, Harvest, Pump, Sort, Sow, Till
from .groundwork import Work
from .lake import OUTFLOW, SPRING
from .machines import Repair, Search
from .planting import Spot
from .pond import POND
from .sky import night

FOLDER = "assets/sounds/"
CHOICES = "full", "low", "off"
GAIN = {"full": 1., "low": .4, "off": 0.}
SAVE_KEY = "mendlands_sound_choice"     # in ui.data, kept with the presentation
LOOPS = "wind", "rain", "water", "fire", "insects", "crickets", "engine"
EASE = 1.6                  # part of the way to its new loudness a loop goes in a second
HEARD = 70.                 # metres from the eye of the works which are heard
NEAR = 60.                  # metres from the eye where the small animals are heard the loudest, and twice as far where they are not any more
MUSIC = {6: "morning", 18: "evening"}   # by hour
MUSIC_GAIN = .34
QUIET = 100.                # seconds from a piece to the next, whatever the speed of the game
VOICES = 4                  # works heard at once


def strength(away, reach):
    """Loudness of what is at a distance, from 1 to 0."""
    return max(0., 1 - away / reach) ** 2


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
        self.playing = {}           # loudness each loop was last given
        self.rng = Random(5)
        self.next = {}              # when each voice may be heard again
        self.time = 0.
        self.played = None          # (day, hour) of the last music
        self.quiet = 0.             # time before which there is no other one
        self.engine = 0.            # loudness of the machines, see machine_view.py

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

    def play(self, ui, name, volume):
        if self.gain and volume > .01:
            ui.sound(f"{FOLDER}{name}.wav", volume=min(1., volume * self.gain))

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
            level = self.levels[name] = self.levels[name] + (wanted[name] - self.levels[name]) * (1 - math.exp(-EASE * dt))
            volume = round(level * self.gain, 2)
            if volume != self.playing.get(name, 0.):
                self.playing[name] = volume
                ui.sound(f"{FOLDER}{name}.wav", volume=volume, loop=True)
        if not paused:
            for name, volume in self.voices(town, camera, hour):
                self.play(ui, name, volume)
            self.music(ui, town)

    def ambience(self, town, camera, hour):
        """{loop: loudness from 0 to 1}"""
        eye, terrain, animals = camera.eye, town.terrain, town.animals
        x, z = camera.target[0], camera.target[2]
        dark, high = night(hour), max(0., eye[1] - terrain.ground(eye[0], eye[2]))
        near = max(0., min(1., 2 - math.dist(eye, camera.target) / NEAR)) if town.nature.trees or animals.present else 0.
        alive = near * min(1., 2.5 * terrain.alive(min(terrain.size_m - 3, max(0., x)), min(terrain.size_m - 3, max(0., z))))
        insects = alive * min(1., animals.number("insects") / 25)
        lake = town.lake
        streams = [(math.dist(eye, (a, terrain.height(a, b), b)), reach) for on, (a, b), reach in ((lake.runs, SPRING, 45.), (lake.linked and lake.full, OUTFLOW, 90.)) if on]
        fire = math.dist(eye, (FIRE[0], terrain.height(*FIRE), FIRE[1]))
        storm = town.storm
        rain = float(town.rain)
        return {"wind": min(1., .22 + .30 * min(1., high / 150) - .10 * alive + .18 * rain + .6 * storm), "rain": .55 * rain,
                "water": .6 * max((strength(away, reach) for away, reach in streams), default=0.), "fire": .55 * strength(fire, 32.) * town.fire,
                "insects": .5 * insects * (1 - dark) * (1 - rain), "crickets": .5 * insects * dark * (1 - rain), "engine": self.engine}

    def voices(self, town, camera, hour):
        """[(sound, loudness)] of what is heard once, at this frame."""
        found, eye, animals, terrain = [], camera.eye, town.animals, town.terrain
        dark, close = night(hour), max(0., min(1., 2 - math.dist(eye, camera.target) / (2 * NEAR)))
        dawn = 1 + 1.5 * (5 < hour < 9)
        for name, count, every in (("bird", animals.number("birds") * (1 - dark) * dawn, 26.), ("frog", animals.number("frogs") * (.35 + 1.3 * dark), 16.), ("owl", animals.number("birds") * (dark > .9), 500.),
                                   ("splash", animals.number("fish") * strength(math.dist(eye, (POND[0], 33., POND[1])), 90.), 90.)):
            if count and close and self.due(name, every / count):
                many = {"bird": 4, "frog": 2}.get(name, 0)
                found.append((f"{name}_{self.rng.randint(1, many)}" if many else name, close * self.rng.uniform(.15, .45)))
        workers = []
        for agent in town.agents:
            if sound := work_sound(agent):
                loud = strength(math.dist(eye, (agent.x, terrain.height(agent.x, agent.z), agent.z)), HEARD)
                if loud > .02:
                    workers.append((loud, agent.id, sound))
        for loud, number, (name, many, every) in sorted(workers, reverse=True)[:VOICES]:
            if self.due(number, every, .12):
                found.append((f"{name}_{self.rng.randint(1, many)}" if many else name, .5 * loud * self.rng.uniform(.7, 1.)))
        return found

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
