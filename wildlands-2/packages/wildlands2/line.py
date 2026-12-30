"""Session of the mechanical world: the locomotive to drive, the lifts and the cable car to ride."""

import math

from . import railway
from .building import FLOOR
from .expedition import Expedition
from .finale import ease
from .i18n import translate
from .mechanical import CELLAR, FAR_RIDGE, HILL, LANDING, RIDGE, SHAFT, STEAM, TOWER
from .tasks import near
from .voxels import GROUND

TOP, SLOW, FORCE = 17., 3., 7.      # speeds of the locomotive, in metres per second, and its acceleration
CAB, SEAT = 1.25, -2.               # height of the floor of the cab, and its place behind the middle
DEPOT = railway.closest(STEAM[0]+3, STEAM[1]+20)


class Ride:
    """A machine which goes to and fro between two landings."""

    def __init__(self, low, high, model, seconds, mission, step, hang=0., stops=None):
        """The landings are free cells, and `stops` the ones where the player waits, if they differ. It works once the objective `step` of `mission` is reached."""
        self.ends, self.model, self.seconds, self.since, self.hang = (low, high), model, seconds, (mission, step), hang
        self.stops = stops or self.ends

    def ready(self, story):
        return story.index > self.since[0] or story.index == self.since[0] and story.step >= self.since[1]

    def place(self, share):
        a, b = self.ends
        sag = -self.hang*4*share*(1-share)
        return a[0]+.5+(b[0]-a[0])*share, a[1]+(b[1]-a[1])*share+sag, a[2]+.5+(b[2]-a[2])*share


RIDES = {
    "tower": Ride((TOWER[0], FLOOR, TOWER[1]), (TOWER[0], GROUND+LANDING+1, TOWER[1]), "cage", 5., 6, 7,
                  stops=((TOWER[0], FLOOR, TOWER[1]), (TOWER[0], GROUND+LANDING+1, TOWER[1]+3))),
    "cable": Ride((RIDGE[0]-1, GROUND+HILL+1, RIDGE[1]), (FAR_RIDGE[0]+1, GROUND+HILL+1, FAR_RIDGE[1]), "coach", 16., 6, 8, 5.),
    "heart": Ride((SHAFT[0], CELLAR+1, SHAFT[1]), (SHAFT[0], FLOOR, SHAFT[1]), "cage", 7., 9, 0),
}


def stage(story, mission, step=0):
    """Whether an objective is complete."""
    return story.index > mission or story.index == mission and story.step > step


class Line(Expedition):
    fuel = False

    def __init__(self, plot, saved):
        super().__init__(plot, saved)
        saved = saved or {}
        story = self.world
        story.train = {"at": float(saved.get("train", DEPOT)), "speed": 0.}
        story.trips, story.riding = set(), None
        self.cabins = {name: float(value) for name, value in saved.get("cabins", {}).items() if name in RIDES}
        for name in RIDES:
            self.cabins.setdefault(name, 1. if name == "heart" else 0.)
        self.share, self.way, self.rolled = 0., 1, 0.
        self.turned = 0.         # turns of the wheels of the locomotive
        self.campaign.running = story.index

    def snapshot(self):
        saved = super().snapshot()
        cabins = dict(self.cabins)
        if self.world.riding in RIDES:           # the save finds the player at the landing left
            name = self.world.riding
            cabins[name] = float(self.way < 0)
            x, y, z = self.exit(name, self.way < 0)
            saved["position"] = [x, y, z]
        elif self.world.riding == "train":
            saved["position"] = self.beside()
        return {**saved, "train": self.world.train["at"], "cabins": cabins}

    def progressed(self):
        super().progressed()
        self.campaign.running = self.world.index

    # Places.
    def cab(self):
        """Feet of the driver of the locomotive."""
        x, z, yaw = railway.pose(self.world.train["at"])
        return [x+SEAT*math.sin(yaw), FLOOR+CAB, z+SEAT*math.cos(yaw)]

    def beside(self):
        """Ground beside the cab."""
        x, z, yaw = railway.pose(self.world.train["at"])
        for side in (2.6, -2.6, 3.4, -3.4):
            place = [x+SEAT*math.sin(yaw)+side*math.cos(yaw), float(FLOOR), z+SEAT*math.cos(yaw)-side*math.sin(yaw)]
            if self.campaign.fits(self.campaign.footprint(place[0], place[2]), FLOOR):
                break
        return self.campaign.settle(place)

    @staticmethod
    def exit(name, high):
        x, y, z = RIDES[name].stops[int(high)]
        return [x+.5, float(y), z+.5]

    def trained(self):
        """Whether the locomotive is ready to leave."""
        return stage(self.world, 2, 8)

    def close(self):
        """Machine which can be boarded here, or None."""
        story, (x, y, z) = self.world, self.position
        if story.drone is not None or story.riding:
            return None
        for name, ride in RIDES.items():
            if ride.ready(story) and any(near(self.position, end) and math.hypot(x-end[0]-.5, z-end[2]-.5) < 1.9 for end in ride.stops):
                return name
        a, _, c = self.cab()
        return "train" if self.trained() and math.hypot(a-x, c-z) < 3.4 and abs(y-FLOOR) < 2 else None

    # Actions.
    def interact(self, choice=None):
        story = self.world
        if story.riding == "train":
            if abs(story.train["speed"]) > SLOW:
                story.message = "Slow down before you get off."
                return False
            story.riding, story.train["speed"], story.message = None, 0., ""
            self.position = self.beside()
            return True
        if story.riding:
            return False
        if super().interact(choice):
            return True
        name = self.close()
        if name is None:
            return False
        story.riding, story.message = name, ""
        self.controls.lift = self.rolled = 0.
        if name != "train":
            ends = RIDES[name].stops
            self.way = 1 if math.dist(self.position, ends[0]) < math.dist(self.position, ends[1]) else -1
            self.share = 0.
            self.cabins[name] = float(self.way < 0)
        else:
            self.yaw = railway.pose(story.train["at"])[2] % math.tau
        return True

    def update(self, ui, dt):
        story = self.world
        if not story.riding:
            return super().update(ui, dt)
        controls = self.controls
        press = controls.pressed(ui)
        if ui.key("b") or "right_thumb" in press:
            controls.third_person = not controls.third_person
        _, forward = controls.read(ui, self, dt)
        changed = False
        if story.riding == "train":
            self.roll(forward, bool(ui.key_down("space")), dt)
            self.position = self.cab()
        else:
            name, ride = story.riding, RIDES[story.riding]
            self.share = min(1., self.share+dt/ride.seconds)
            smooth = ease(self.share)
            self.cabins[name] = smooth if self.way > 0 else 1-smooth
            self.position = list(ride.place(self.cabins[name]))
            if self.share >= 1:
                story.riding = None
                story.trips.add(name)
                self.position = self.exit(name, self.way > 0)
                changed = True
        controls.animate(0., dt)
        self.journey.walk(self.position)
        changed = story.current.tick(story, self.position, dt) or changed
        y_pressed = bool(ui.gamepad("y"))
        wanted = ui.key("e") or ui.key("f") or "right_trigger" in press or y_pressed and not self.previous_y
        self.previous_y = y_pressed
        if wanted and self.interact():
            changed = True
        self.progressed()
        if changed:
            self.store(ui)

    def roll(self, forward, brake, dt):
        """Drive the locomotive during a frame. The view turns with the rails."""
        train = self.world.train
        speed, former = train["speed"], railway.pose(train["at"])[2]
        if brake or not forward:
            loss = (3*FORCE if brake else 1.6)*dt
            speed = math.copysign(max(0., abs(speed)-loss), speed)
        else:
            push = FORCE*(2. if speed*forward < 0 else max(.1, 1-abs(speed)/TOP))
            speed = max(-6., min(TOP, speed+forward*push*dt))
        train["speed"], train["at"] = speed, (train["at"]+speed*dt) % railway.LENGTH
        self.turned = (self.turned+speed*dt/3.6) % 1.
        self.rolled += abs(speed)*dt
        if self.rolled > 30:
            self.world.trips.add("train")
        self.yaw = (self.yaw+math.remainder(railway.pose(train["at"])[2]-former, math.tau)) % math.tau

    # Screen.
    def view(self, ui, dt, height, advice):
        """The driver sees the train from behind in the outside view."""
        story, controls = self.world, self.controls
        if story.riding == "train" and controls.third_person and not self.overlook:
            view, x, y, z = controls.view, *self.position

            def follow(session):
                ahead = controls.facing(session.yaw)
                eye = x-ahead[0]*13, max(y+2.4, y+4.6-ahead[1]*13), z-ahead[2]*13
                return eye, (x+ahead[0]*6, y+1.6+ahead[1]*6, z+ahead[2]*6), True
            controls.view = follow
            try:
                super().view(ui, dt, height, advice)
            finally:
                controls.view = view
        else:
            super().view(ui, dt, height, advice)

    def hint(self):
        story = self.world
        if self.overlook:
            return super().hint()
        if story.riding == "train":
            return "  |  ".join((translate("W / S  Throttle"), translate("Space  Brake"), translate("E  Get off"),
                                 f"{abs(story.train['speed'])*3.6:.0f} km/h"))
        if story.riding:
            return translate("Hold on")
        text = super().hint()
        return translate("Press E / Y to get on") if self.close() and not self.busy() else text

    def busy(self):
        """Whether the objective itself uses this place."""
        task = self.world.current
        if self.world.over or getattr(task, "trips", None) or hasattr(task, "beacon") or hasattr(task, "lift"):
            return False
        target = task.target(self.world, self.position)
        return bool(target) and near(self.position, target)
