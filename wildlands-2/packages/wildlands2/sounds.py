"""Sounds and music of the game, found by comparing the session with that of the previous frame."""

import math
import random

from . import reunion
from .depths import Depths
from .drowned import DECK, MEADOW, TOWER
from .islands import SkyIslands
from .lighthouse import BEAM, LAKE, TURF
from .mechanical import BALLAST, MOSS, TIMBER
from .observatory import Observatory
from .realms import EARTH, FIRE, LAND, LIGHT, METAL, SITES, realm
from .sanctuary import Sanctuary
from .valley_decor import LEAVES
from .voxels import FLUID, HUMUS, ROAD, SAND, SOIL
from .world import GRASS, PLANK, WATER

FOLDER = "assets/sounds/"
MUSIC = "assets/music/"
TRACKS = {"wildlands2_builders_world": "valley", "wildlands2_orma_world": "planet", "wildlands2_realms_world": "realms",
          "wildlands2_drowned_world": "sea", "wildlands2_mechanical_world": "works",
          "wildlands2_lighthouse_world": "lighthouse"}     # by save; "home" elsewhere
SCORE = .8                   # loudness of the music at its full volume
SWELL = 3.                   # seconds for a piece to come or go
HUSH = 6.                    # seconds without music after a note of a puzzle, which must be heard
# Loops of the realms of campaign C, in the order of its sites.
REALMS = ({}, {"water": .25}, {"fire": .5}, {"gusts": .45}, {"shimmer": .16}, {}, {"hum": .25}, {}, {"clockwork": .28}, {"shimmer": .1})
FADE = 1.2                   # seconds for an ambience to come or go
QUICK = {"rover_low": .25, "rover_mid": .25, "rover_high": .25, "screw": .3, "wake": .3, "under": .25, "gravel": .2, "chain": .2, "slide": .12}
STRIDE = 1.9                 # blocks between two footsteps
BIRDS, OWL, DROPS = ("bird_1", "bird_2", "bird_3"), ("owl",), ("drop_1", "drop_2", "drop_3")
GULLS, DEEP = ("gull_1", "gull_2", "bird_3"), ("bubble_1", "bubble_2", "bubble_3", "whale")
STROKE = 3.2                 # blocks between two strokes of the swimmer
TOOLS = {"axe": "chop", "reinforced pickaxe": "mine", "metal pick": "mine", "torches": "place", "work hammer": "chop", "wrench": "tool",
         "multi-tool": "tool", "scanner": "tool",
         "maul": "chop", "stone pickaxe": "mine"}
MACHINES = {"steam": .3, "train": .5, "conveyor": .3, "gears": .22, "heartbeat": .8, "heart asleep": .4}     # loops of the works
STONY = (FIRE, METAL)        # realms of bare rock
ACTION_KEYS = "123456efgnv"


def surface(session):
    """Kind of footstep for the ground under the player."""
    x, y, z = session.position
    block = session.campaign.block(math.floor(x), math.floor(y-.01), math.floor(z)) if session.campaign else GRASS
    if block == SAND:
        return "grass" if session.climate > .6 else "sand"
    if LAND <= (block or 0) < LAND+len(SITES):
        site = SITES[block-LAND]
        return "sand" if site in (EARTH, LIGHT) else "stone" if site in STONY else "grass"
    if TOWER <= (block or 0) <= MEADOW:
        return "grass" if block == MEADOW else "wood" if block == DECK else "stone"
    if block in (MOSS, TIMBER, TURF, BEAM):
        return "grass" if block in (MOSS, TURF) else "wood"
    if block in (SOIL, HUMUS, ROAD, BALLAST):
        return "sand"
    return "grass" if block in (None, GRASS, LEAVES) else "wood" if block == PLANK else "stone"


def shore(session):
    """Loudness of the water around the player, from 0 to 1."""
    if not session.campaign:
        return 0.
    if hasattr(session.campaign, "sea"):          # the sea around the islands
        return max(0., 1-abs(session.position[1]-session.campaign.sea)/26)
    x, y, z = (math.floor(value) for value in session.position)
    near = [math.hypot(a, c) for a in range(-8, 9, 2) for c in range(-8, 9, 2) for b in (-1, 0, 2)
            if session.campaign.block(x+a, y+b, z+c) in (WATER, FLUID, LAKE)]
    return max(0., 1-min(near)/10) if near else 0.


def pieces(session):
    """Number of pieces the player has placed on the current building site."""
    shelter = getattr(session.world, "shelter", None)
    if shelter is not None:
        return len(shelter.cells)+(shelter.bed is not None)
    return len(getattr(getattr(session.world, "current", None), "pieces", ()))


class Sounds:
    def __init__(self):
        self.session = self.last = None
        self.levels = {}     # loops being played: name -> loudness
        self.scores = {}     # pieces of music being played: name -> share of the volume
        self.hush = 0.       # time until which the music keeps quiet
        self.walked = self.water = self.moment = 0.
        self.next_call = self.next_shore = self.stored = self.next_chime = self.next_creak = 0.

    def effect(self, ui, name, volume=1.):
        ui.sound(FOLDER+name+".wav", volume=volume*self.gain)

    def music(self, ui, session, volume, hidden):
        """Fade the music towards the piece of the scenario, or that of its finale."""
        name = "home"
        if session is not None:
            name = TRACKS.get(session.save_key, "home")
            if any(getattr(session, scene, None) is not None for scene in ("scene", "reunion")) or getattr(session.world, "finale", None) is not None:
                name = "finale"
        clock, dt = ui.time(), max(0., min(.1, ui.dt()))
        if hidden:
            self.hush = clock+HUSH
        for piece in {name, *self.scores}:
            level = self.scores.get(piece, 0.)
            goal = 1. if piece == name and clock >= self.hush else 0.
            if not level and not (goal and volume):
                continue
            # It leaves faster before a puzzle.
            step = dt/(.4 if clock < self.hush else SWELL)
            self.scores[piece] = level = level+max(-step, min(step, goal-level))
            ui.sound(MUSIC+piece+".mp3", volume=level*volume*SCORE, loop=True)

    def frame(self, ui, session, setting, music):
        """Play the sounds of the frame just drawn, for two volumes from 0 to 1."""
        self.gain = setting
        notes = self.notes(session, setting)
        if not ui.active():
            return
        started = session is not self.session
        if self.levels and (started or not setting):
            ui.stop_sound()
            self.levels.clear()
            self.scores.clear()
        self.music(ui, session, music, bool(notes))
        if started:
            self.session, self.last, self.walked, self.water = session, None, 0., 0.
            self.next_shore, self.next_call = 0., ui.time()+4
        if not setting:
            self.last = None
            return
        if ui.pressed or started:
            self.effect(ui, "touch", .6)
        for note in notes:
            self.effect(ui, f"note_{note+1}", .9)
        if session is None:
            return
        now, last = self.look(ui, session), self.last
        self.last = now
        if last:
            self.events(ui, session, now, last)
        self.ambience(ui, session, now, last)

    @staticmethod
    def notes(session, setting):
        """Notes of a melody puzzle since the previous frame."""
        world = getattr(session, "world", None)
        melody = getattr(world, "melody", None) or getattr(getattr(world, "current", None), "melody", None)
        if melody is None:
            return ()
        melody.muted = not setting
        notes, melody.notes = melody.notes, []
        return notes

    def look(self, ui, session):
        """Everything the sounds depend on."""
        helper, world = getattr(session, "help", None), session.world
        workshop, journey = getattr(session, "workshop", None), getattr(session, "journey", None)
        ended = (getattr(session, "closure", None) or getattr(session, "scene", None)) is not None
        return {
            "goal": helper.key if helper else session.step, "advice": helper.level if helper else 0,
            "pages": (workshop and workshop.mode, session.show_help, getattr(session, "parchment_open", False),
                      getattr(session, "journal", False)),
            "secrets": len(journey.found) if journey else 0,
            "ended": ended or getattr(world, "finale", None) is not None,
            "swing": session.hotbar.swing, "pieces": pieces(session), "position": tuple(session.position),
            "swimming": getattr(session, "swimming", False), "sonar": getattr(getattr(world, "current", None), "age", None),
            "driving": bool(getattr(world, "driving", False)), "riding": getattr(world, "riding", None), "lift": session.controls.airborne, "fall": getattr(session, "speed_up", 0.)}

    def events(self, ui, session, now, last):
        clock = ui.time()
        if ui.stored:
            self.stored = clock
        if now["ended"] and not last["ended"]:
            return self.effect(ui, "complete", .8)
        if now["ended"]:
            return
        if now["pages"] != last["pages"]:
            self.effect(ui, "page", .8)
        if now["advice"] > last["advice"]:
            self.effect(ui, "hint", .7)
        if now["secrets"] > last["secrets"]:
            self.effect(ui, "secret", .8)
        elif clock >= self.next_chime and getattr(session, "journey", None):
            reach = 16 if session.journey.valley else 34
            away = session.journey.distance(session.position)
            if away < reach:
                self.next_chime = clock+1.4+2.2*away/reach
                self.effect(ui, "chime", .15+.5*(1-away/reach))
        sailing = hasattr(session, "swimming") and not session.world.over
        if now["driving"] != last["driving"]:
            powered = not sailing or session.powered
            self.effect(ui, ("rover_start" if now["driving"] else "rover_stop") if powered else "creak_1", .6)
        if now["riding"] != last["riding"]:
            self.effect(ui, "whistle" if now["riding"] == "train" else "lock", .6)
        if now["swimming"] and not last["swimming"] or sailing and self.sunk(session, now) and not self.sunk(session, last):
            self.effect(ui, "dive", .6)
        if now["goal"] == last["goal"] and isinstance(now["sonar"], float) and now["sonar"] < last["sonar"]:
            self.effect(ui, "sonar", .7)
        self.action(ui, session, now, last)
        self.steps(ui, session, now, last)
        goal, former = now["goal"], last["goal"]
        if goal != former and goal is not None and former is not None:
            # In the valley the goal also changes on foot, from one place to another.
            valley = isinstance(goal, tuple) and isinstance(goal[0], str)
            if not valley or goal[0] == former[0] and clock-self.stored < 1:
                self.effect(ui, "success", .7)

    def action(self, ui, session, now, last):
        change = now["pieces"]-last["pieces"] if now["goal"] == last["goal"] else 0
        done = getattr(session, "event", None)       # of the tutorial and the free mode
        if done:
            session.event = None
            self.effect(ui, done, .7)
        elif change:
            self.effect(ui, "place" if change > 0 else "remove", .7)
        elif now["swing"] > last["swing"]:
            self.effect(ui, TOOLS.get(session.hotbar.swing_item, "touch"), .7)
        elif ui.stored and not ui.pressed and (any(session.controls.buttons)
                                               or any(ui.key(key) for key in ACTION_KEYS)):
            self.effect(ui, "touch", .7)

    @staticmethod
    def sunk(session, state):
        """Whether the ears are under water."""
        return (state["driving"] or state["swimming"]) and state["position"][1] < session.campaign.sea-1.8

    @staticmethod
    def sailing(session, sunk):
        """Loops of a vessel under way."""
        pace = min(1., abs(session.speed)/11)
        return {"wake": 0. if sunk else .4*pace, "screw": .1+.3*pace if session.powered else 0.}

    @staticmethod
    def engine(vehicles, now, last, dt):
        """Three loops of the engine, mixed by its speed, and the ground under the wheels."""
        if vehicles.kind == "rover":
            speed, rev, gas, ground = abs(vehicles.speed), vehicles.rev, vehicles.gas, vehicles.ground/4
        else:                                    # without the physics
            speed = math.dist(now["position"], last["position"])/dt if last and dt else 0.
            rev = gas = min(1., speed/11)
            ground = 1.
        loud = .17+.12*gas+.08*rev
        return {"rover_low": loud*max(0., 1-2*rev), "rover_mid": loud*(1-abs(2*rev-1)),
                "rover_high": loud*max(0., 2*rev-1), "gravel": .3*min(1., speed/11)*ground}

    def machines(self, ui, session):
        """Loops of the mechanisms, of the crates and of the flags; their shorter sounds are played."""
        bodies, vehicles = session.motion.bodies, getattr(session, "vehicles", None)
        for owner in (bodies, vehicles) if vehicles else (bodies,):
            for name, volume in owner.heard[-3:]:
                self.effect(ui, name, volume)
            owner.heard.clear()
        moving = min(1., bodies.moving*1.6)
        if moving > .06 and ui.time() >= self.next_creak:
            self.next_creak = ui.time()+random.uniform(.8, 1.7)
            self.effect(ui, f"creak_{random.randint(1, 3)}", .25+.45*moving)
        flags, winch = getattr(session, "flags", None), getattr(getattr(session, "hoists", None), "running", False)
        return {"chain": max(.3*winch, .5*moving if moving > .06 else 0.), "slide": .5*min(1., bodies.sliding/2.5),
                "flap": .35*max(0., flags.loudness(session)) if flags else 0.}

    def steps(self, ui, session, now, last):
        world = session.world
        if (getattr(world, "driving", False) or getattr(world, "drone", None) or getattr(session, "fly", False)
                or now["riding"] or isinstance(world, SkyIslands) and (world.flight or world.travel)):
            self.walked = 0.
            return
        if last["lift"] and not now["lift"] or last["fall"] < -3 and not now["fall"]:
            self.effect(ui, "land", .5)
            self.walked = 0.
        (x, _, z), (a, _, c) = now["position"], last["position"]
        distance = math.hypot(x-a, z-c)
        if distance > 2 or now["lift"] or now["fall"] > 0:
            return
        self.walked += distance
        if now["swimming"]:
            if self.walked > STROKE:
                self.walked = 0.
                self.effect(ui, "swim", random.uniform(.25, .4))
            return
        if self.walked > STRIDE:
            self.walked = 0.
            self.effect(ui, f"step_{surface(session)}_{random.randint(1, 3)}", random.uniform(.28, .42))

    def ambience(self, ui, session, now, last):
        """Fade the loops towards those of the place, with a few creatures."""
        world, clock, dt = session.world, ui.time(), max(0., min(.1, ui.dt()))
        if clock >= self.next_shore:
            self.next_shore, self.water = clock+.5, shore(session)
        wanted = {"water": .4*self.water}
        climate = getattr(session, "climate", None)
        callers = BIRDS
        if climate is not None:
            heard = session.finale_meshes.heard
            wanted.update(desert=session.plot.desert*(1-climate), wind=.35*max(climate, 1-2*session.plot.desert), rain=.5*("drop" in heard),
                          rocket=.8*("flame" in heard), drone=.25*(world.drone is not None and session.plot.flyer == "drone"))
            wanted.update((name, volume) for name, volume in MACHINES.items() if name in heard)
            heard.clear()
            models = session.finale_meshes
            wanted.update(models.loops)
            for name, volume in models.calls.items():
                self.effect(ui, name, volume)
            models.loops.clear()
            models.calls.clear()
            afloat = hasattr(session, "swimming") and not world.over
            if world.driving:
                wanted.update(self.sailing(session, self.sunk(session, now)) if afloat else self.engine(session.vehicles, now, last, dt))
            if afloat:
                wet = self.sunk(session, now)
                wanted.update(water=0., sea=0. if wet else .45*self.water, under=.6 if wet else 0., desert=0.)
                if wet:
                    wanted["wind"] = 0.
                callers = DEEP if wet else GULLS if self.water else ()
            if "heartbeat" in wanted or "heart asleep" in wanted:       # chamber under the ground
                wanted.update(cave=.35, wind=0., desert=0.)
                callers = DROPS
            if session.save_key == "wildlands2_realms_world":
                site, away = realm(math.floor(session.position[0]), math.floor(session.position[2]))
                near = max(0., min(1., (50-away)/20))
                for name, volume in REALMS[site].items():
                    wanted[name] = max(wanted.get(name, 0.), volume*near)
            if session.save_key == "wildlands2_lighthouse_world" and climate < .4:
                deep = session.plot.clouds(world, session.position) > 3
                wanted.update({"cave": .5, "wind": 0.} if deep else {"night": .5, "wind": .12})
                callers = DROPS if deep else OWL
            elif climate < .4 and session.plot.desert > .5:
                callers = ()
            elif session.plot.clouds(world, session.position) > 3:
                wanted["night"], callers = .5, OWL     # the dusk of the realm of shadow
        elif isinstance(world, Depths) and session.local_position()[1] < 0:
            wanted["cave"], callers = .6, DROPS
        elif isinstance(world, Observatory) and world.stage in (5, 6):
            wanted.update(night=.5, wind=.15)
            callers = OWL
        else:
            wanted["wind"] = .7 if isinstance(world, SkyIslands) else .35
            if isinstance(world, Sanctuary) and world.stage == 10:
                gate = session.campaign.district_for_play(session.position).position(world.layout["portal"])
                near = max(0., 1-math.dist(gate, session.position)/16)
                wanted["hum"] = .4 if world.finale is not None else .35*near
        wanted.update(self.machines(ui, session))
        moment = getattr(session, "reunion", None)
        if moment is not None:
            if moment > reunion.BEATING:
                wanted["heartbeat"] = .7
            for name, volume in reunion.cues(self.moment, moment):
                self.effect(ui, name, volume)
        self.moment = moment or 0.
        for name in wanted.keys() | self.levels.keys():
            level, goal = self.levels.get(name, 0.), wanted.get(name, 0.)
            if not level and goal < .01:
                continue
            step = dt/QUICK.get(name, FADE)
            level += max(-step, min(step, goal-level))
            if level < .005 and goal < .01:
                level = 0.
                self.levels.pop(name, None)
            else:
                self.levels[name] = level
            # A loop is started once; the next calls only set its volume.
            ui.sound(FOLDER+name+".wav", volume=level*self.gain, loop=True)
        if callers and clock >= self.next_call:
            self.next_call = clock+random.uniform(4, 11)
            self.effect(ui, random.choice(callers), random.uniform(.25, .6))
