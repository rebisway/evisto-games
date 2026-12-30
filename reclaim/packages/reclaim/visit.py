"""The map seen on foot: through somebody's eyes or from behind, the visitor's or an inhabitant's."""
import math

from .camera import Camera
from .camp import solids
from .people import eyes_of
from .plants import trunks
from .walker import RUN, WALK, Walker

VIEWS = None, "eyes", "behind"      # None: the camera above the ground
MOUSE = 3.8                 # radians for a move as wide as the picture
TURN, TILT = 1.9, 1.2       # radians in a second with the keys
STEEPEST = 1.35
SHOULDERS = 1.45            # metres above the ground: point looked at from behind
CLOSE, FAR = 1.8, 14.       # metres behind somebody
ABOVE = .35                 # metres kept between the eye and the ground
SMOOTH = 6.                 # how fast the view turns with an inhabitant


class WalkCamera(Camera):
    """An eye put somewhere, with a direction; above 0, `rise` looks up."""
    fov = 60

    def __init__(self):
        super().__init__(0, 0)
        self.rise, self.distance, self.place, self.near = 0., 4.5, (0., 0., 0.), .2

    nearest = property(lambda self: self.near)
    eye = property(lambda self: self.place)
    target = property(lambda self: tuple(a + b for a, b in zip(self.place, self.ahead)))

    @property
    def ahead(self):
        flat = math.cos(self.rise)
        return flat * math.sin(self.yaw), math.sin(self.rise), flat * math.cos(self.yaw)

    def look(self, turn, rise):
        self.yaw = (self.yaw + turn) % math.tau
        self.rise = min(STEEPEST, max(-STEEPEST, self.rise + rise))


class Visit:
    def __init__(self):
        self.view = None
        self.walker = None          # the visitor
        self.followed = None        # number of the inhabitant whose life is seen instead
        self.facing = 0.            # where this inhabitant looks, without sudden turns
        self.camera = WalkCamera()
        self.captured = False       # the mouse turns the view

    def person(self, town):
        return self.walker if self.followed is None else town.agents[self.followed]

    def follow(self, town, number):
        """See the life of an inhabitant, or lead the visitor again when `number` is None."""
        if number is None and self.followed is not None:
            self.walker.x, self.walker.z = town.agents[self.followed].x, town.agents[self.followed].z
            self.walker.settle(town.paths)
        self.followed = number
        if number is not None:
            self.facing = self.camera.yaw = town.agents[number].heading

    def next_view(self, town, camera, chosen):
        """From above, to the eyes, to behind, and above again, at the same place."""
        self.view = VIEWS[(VIEWS.index(self.view) + 1) % len(VIEWS)]
        if self.view == "eyes":
            self.walker = Walker(camera.x, camera.z, camera.yaw)
            self.walker.settle(town.paths)
            self.camera.yaw, self.camera.rise, self.followed = camera.yaw, 0., None
            if chosen and chosen[0] == "agent":
                self.follow(town, chosen[1])
        elif self.view == "behind":
            self.camera.rise = min(-.12, self.camera.rise)
        else:
            person = self.person(town)
            camera.x, camera.z, camera.yaw = person.x, person.z, self.camera.yaw

    def next_person(self, town):
        numbers = None, *range(len(town.agents))
        self.follow(town, numbers[(numbers.index(self.followed) + 1) % len(numbers)])

    def update(self, ui, town, part, clock, dt):
        """Read the keys, walk and put the eye in its place. `part` is the one of the tick, `clock` the time of the picture."""
        def way(more, less):
            return any(map(ui.key_down, more)) - any(map(ui.key_down, less))

        camera, terrain = self.camera, town.terrain
        circles = (*solids(town.gone_ruins), *trunks(town.plants))
        side, ahead = way(("d",), ("a", "q")), way(("up", "w", "z"), ("down", "s"))
        camera.look(TURN * dt * way(("r", "right"), ("e", "left")), TILT * dt * way(("pageup",), ("pagedown",)))
        camera.distance = min(FAR, max(CLOSE, camera.distance * .87 ** ui.wheel()))
        if self.followed is not None and (side or ahead):       # the visitor goes on from there
            self.follow(town, None)
        if self.followed is None:
            walker = self.walker
            walker.move(terrain, circles, side, ahead, camera.yaw, (RUN if ui.key_down("shift") else WALK) * dt)
            if self.view == "eyes":
                walker.heading = camera.yaw
            elif walker.moving:
                walker.heading += gap(walker.heading, camera.yaw + math.atan2(side, ahead)) * (1 - math.exp(-10 * dt))
            x, z, heading = walker.x, walker.z, walker.heading
        else:
            x, z, heading = town.agents[self.followed].place(part)
            turn = gap(self.facing, heading) * (1 - math.exp(-SMOOTH * dt))
            self.facing += turn
            camera.look(turn, 0)
        at = x, terrain.height(x, z), z
        if self.view == "eyes":
            place = eyes_of(town, self.person(town), at, heading, part, clock)
        else:
            place = self.behind(terrain, circles, (x, at[1] + SHOULDERS, z))
        camera.x, camera.z = x, z
        camera.place = place[0], max(place[1], terrain.ground(place[0], place[2]) + ABOVE), place[2]

    def behind(self, terrain, circles, middle):
        """The place of the eye behind somebody, closer when something would be in between."""
        ahead, distance = self.camera.ahead, self.camera.distance
        while True:
            x, y, z = (a - distance * b for a, b in zip(middle, ahead))
            if distance < CLOSE or not any(math.hypot(x - cx, z - cz) < radius for cx, cz, radius in circles):
                return x, y, z
            distance *= .85

    def look(self, ui, wanted):
        """A click in the picture has the mouse turn the view, until Escape."""
        moves = ui.capture_mouse(bool(self.view and wanted))
        self.captured = moves is not None
        if moves:
            self.camera.look(MOUSE * moves[0], MOUSE * moves[1])


def gap(a, b):
    """The shortest turn from an angle to another."""
    return (b - a + math.pi) % math.tau - math.pi


def draw_visit(game, ui, tr):
    """The view, then the person."""
    visit, town = game.visit, game.world.settlement
    if ui.button(tr("view_" + (visit.view or "above"))) or ui.key("p"):
        visit.next_view(town, game.camera, game.chosen)
    if visit.view:
        ui.same_line()
        name = tr("me") if visit.followed is None else town.agents[visit.followed].name
        if ui.button(tr("who", name)) or ui.key("n"):
            visit.next_person(town)
