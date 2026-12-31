"""Session of the world without a day: its lifts, its cabin of light and the light of its lamps."""

import math

from .building import FLOOR
from .expedition import Expedition
from .finale import ease
from .i18n import translate
from .lighthouse import ASCENT, DAIS, FERRY, HIGH, HILLTOP, KEEP, PIT, QUAY, SKY, SPIRE, SUMMIT, TOWER
from .line import Ride
from .tasks import near
from .voxels import GROUND

RIDES = {
    "pit": Ride((PIT[0], FLOOR, PIT[1]), (PIT[0], GROUND+HILLTOP+1, PIT[1]), "cage", 6., 2, 9,
                stops=((PIT[0], FLOOR, PIT[1]), (PIT[0]+3, GROUND+HILLTOP+1, PIT[1]))),
    "ascent": Ride((ASCENT[0], FLOOR, ASCENT[1]), (ASCENT[0], SKY+1, ASCENT[1]), "cage", 9., 7, 1,
                   stops=((ASCENT[0], FLOOR, ASCENT[1]), (ASCENT[0], SKY+1, ASCENT[1]-3))),
    "ferry": Ride((FERRY[0], SKY+1, FERRY[1]), (QUAY[0], HIGH+1, QUAY[1]), "light cabin", 14., 8, 0),
    "spire": Ride((SPIRE[0], FLOOR, SPIRE[1]), (SPIRE[0], HIGH+1, SPIRE[1]), "light cabin", 9., 8, 0),
    "tower": Ride((DAIS[0], FLOOR, DAIS[1]), (DAIS[0], SUMMIT+1, DAIS[1]), "cage", 7., 9, 1),
}
# Grounds which the rides join.
LINKS = {"pit": ("land", "hill"), "ascent": ("land", "keep"), "ferry": ("keep", "vault"), "spire": ("land", "vault"), "tower": ("land", "summit")}
DAY = 420.                   # seconds from one dawn to the next one, once the sky turns again
SUNRISE = .08                # hour at which the sun comes up, once the story is over


def region(place):
    """Ground where a place is."""
    x, y, z = place
    if y > HIGH-6:
        return "vault"
    if y > SKY-6 and math.hypot(x-KEEP[0], z-KEEP[1]) < 60:
        return "keep"
    if y > GROUND+10 and math.hypot(x-PIT[0], z-PIT[1]) < 9:
        return "hill"
    return "summit" if y > SUMMIT-4 and math.hypot(x-TOWER[0], z-TOWER[1]) < 20 else "land"


class Ascent(Expedition):
    fuel = False

    def __init__(self, plot, saved):
        super().__init__(plot, saved)
        saved = saved or {}
        self.world.riding, self.world.looking = None, (self.yaw, 0.)
        self.cabins = {name: float(saved.get("cabins", {}).get(name, 0.)) for name in RIDES}
        self.share, self.sense, self.hour = 0., 1, saved.get("hour", 0.)
        self.kindle()

    def snapshot(self):
        saved, cabins = super().snapshot(), dict(self.cabins)
        if self.world.riding:            # the save finds the player at the landing left
            name = self.world.riding
            cabins[name] = float(self.sense < 0)
            saved["position"] = self.exit(name, self.sense < 0)
        return {**saved, "cabins": cabins, "hour": self.hour}

    def kindle(self):
        """Give the world the lamps lit by the player."""
        lamps = set(self.campaign.torches)
        for task in self.world.past():
            glow = getattr(task, "glow", None)
            if hasattr(task, "glows"):
                lamps.update(task.glows())
            elif glow and hasattr(task, "hits"):
                lamps.update(cell for cell, hits in zip(task.cells(self.world), task.hits) if hits >= task.per)
            elif hasattr(task, "passed") and glow:
                lamps.update(task.points[:task.passed])
        lamps = {(x, y+2, z) for x, y, z in lamps}
        if lamps != self.campaign.lamps:
            self.campaign.light(lamps)

    @staticmethod
    def lights(task):
        """Number of lamps which an objective has lit."""
        if hasattr(task, "glows"):
            return len(task.glows())
        if getattr(task, "glow", None):
            return sum(task.hits) if hasattr(task, "hits") else getattr(task, "passed", 0)
        return 0

    def progressed(self):
        super().progressed()
        self.kindle()

    # Rides.
    @staticmethod
    def exit(name, high):
        x, y, z = RIDES[name].stops[int(high)]
        return [x+.5, float(y), z+.5]

    def close(self):
        """Ride which can be boarded here, or None."""
        if self.world.riding:
            return None
        for name, ride in RIDES.items():
            if ride.ready(self.world) and any(near(self.position, stop, 1.9) for stop in ride.stops):
                return name
        return None

    def route(self, target, place):
        """The landing of the next ride when the target is on another ground."""
        start, goal = region(place), region(target)
        if start == "hill" != goal:          # an easy way down
            start = "land"
        if start == goal:
            return target
        waiting, seen = [(start, None)], {start}
        while waiting:
            here, first = waiting.pop(0)
            for name, ends in LINKS.items():
                if here in ends and RIDES[name].ready(self.world):
                    other = ends[1-ends.index(here)]
                    step = first or RIDES[name].stops[ends.index(here)]
                    if other == goal:
                        return step
                    if other not in seen:
                        seen.add(other)
                        waiting.append((other, step))
        return target

    def busy(self):
        """Whether the objective itself uses this place."""
        if self.world.over:
            return False
        target = self.world.current.target(self.world, self.position)
        return bool(target) and near(self.position, target) and region(target) == region(self.position)

    def interact(self, choice=None):
        story = self.world
        if story.riding:
            return False
        task = None if story.over else story.current
        lit = self.lights(task)
        if super().interact(choice):
            self.kindle()
            if self.lights(task) > lit:
                self.finale_meshes.calls["ignite"] = .6, None
            return True
        name = self.close()
        if name is None:
            return False
        story.riding, story.message = name, ""
        ends = RIDES[name].stops
        self.sense = 1 if math.dist(self.position, ends[0]) < math.dist(self.position, ends[1]) else -1
        self.controls.lift = self.share = 0.
        self.cabins[name] = float(self.sense < 0)
        return True

    def update(self, ui, dt):
        story = self.world
        story.looking = self.yaw, self.controls.pitch
        if story.over:
            former, self.hour = self.hour, (self.hour+dt/DAY) % 1.
            if former < SUNRISE <= self.hour:
                self.finale_meshes.calls["rooster"] = .4, None
        if not story.riding:
            lamps = len(self.campaign.torches)
            super().update(ui, dt)
            if lamps != len(self.campaign.torches):
                self.kindle()
                if lamps < len(self.campaign.torches):
                    self.finale_meshes.calls["ignite"] = .5, None
            return
        controls = self.controls
        if ui.key("b") or "right_thumb" in controls.pressed(ui):
            controls.third_person = not controls.third_person
        controls.read(ui, self, dt)
        name, ride = story.riding, RIDES[story.riding]
        self.share = min(1., self.share+dt/ride.seconds)
        smooth = ease(self.share)
        self.cabins[name] = smooth if self.sense > 0 else 1-smooth
        self.position = list(ride.place(self.cabins[name]))
        controls.animate(0., dt)
        self.journey.walk(self.position)
        changed = story.current.tick(story, self.position, dt)
        if self.share >= 1:
            story.riding, changed = None, True
            self.position = self.exit(name, self.sense > 0)
        self.progressed()
        if changed:
            self.store(ui)

    # Screen.
    def light(self, eye=None, clouds=None):
        """The days and the nights follow each other once the sun has risen."""
        climate = self.climate
        if self.world.over and self.scene is None:
            sun = .5+.9*math.cos(math.tau*(self.hour-.35))
            self.climate = .2+.75*max(0., min(1., sun))
        try:
            return super().light(eye, clouds)
        finally:
            self.climate = climate

    def hint(self):
        if self.world.riding:
            return translate("Hold on")
        if not self.overlook and self.close() and not self.busy():
            return translate("Press E / Y to get on")
        return super().hint()
