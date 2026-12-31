"""Session of the drowned lands: swimming, breath and vessels, over the shared expedition."""

import math

from . import drowned
from .controls import Controls
from .drowned import BOXES, FLOAT, LANDING, RIVERBED
from .expedition import Expedition
from .i18n import tr
from .vehicles import Vehicles

SWIM, FINS = 3., 4.4                 # blocks per second
RISE = 3.                            # with Space and C
BOARD = 5.                           # distance to go aboard
DEEPEST, DEEPER = drowned.DEPTH+1., drowned.RIFT_BED+2.2


class Craft:
    """A vessel: speeds, turn, half length and half width, model, height of the seat, and whether it dives."""

    def __init__(self, speed, fast, turn, length, width, model, seat, dives=False):
        self.speed, self.fast, self.turn, self.length, self.width = speed, fast, turn, length, width
        self.model, self.seat, self.dives = model, seat, dives


CRAFTS = {"raft": Craft(6., 7.5, 1.5, 1.8, 1.3, "raft4", (0, .1, -.6)), "boat": Craft(11., 15., 1.3, 2.7, 1.1, "boat4", (0, .08, -1.6)),
          "sub": Craft(10., 14., 1.3, 2.6, 1.3, "sub7", (0, .35, .3), True), "shuttle": Craft(10., 13., 1.2, 3.3, 1.4, "shuttle4", (0, .1, .8))}


def reached(story, mission, step=0):
    return (story.index, story.step) >= (mission, step)


def craft(story):
    """Name of the vessel at this point of the story: None before the raft, "rover" once the sea has gone."""
    if story.over:
        return "rover"
    if story.index == 7 and story.step >= 8:
        return "shuttle"
    return next((name for name, place in (("sub", (5, 7)), ("boat", (1, 7)), ("raft", (0, 3))) if reached(story, *place)), None)


def breath(story):
    """Seconds under water on a full reserve."""
    return next(seconds for place, seconds in (((6, 1), 260.), ((4, 0), 220.), ((2, 7), 170.), ((2, 3), 80.), ((2, 1), 45.), ((0, 0), 30.))
                if reached(story, *place))


class Vessels(Vehicles):
    """Draws the present vessel; the rover comes back on dry land."""

    def __init__(self):
        super().__init__()
        self.name, self.swing = None, 0.

    def rover(self, ui, session, side, forward, dt):
        return super().rover(ui, session, side, forward, dt) if session.world.over else False

    def seat(self):
        if self.name in (None, "rover"):
            return super().seat()
        (x, y, z, yaw), (a, b, c) = self.place, CRAFTS[self.name].seat
        return x+a*math.cos(yaw)+c*math.sin(yaw), y+b, z-a*math.sin(yaw)+c*math.cos(yaw)

    def show_rover(self, ui, session, params, driven):
        self.name = craft(session.world)
        if self.name == "rover":
            return super().show_rover(ui, session, params, driven)
        if self.name is None:
            return []
        x, y, z, yaw = session.world.rover
        sea, kind = session.campaign.sea, CRAFTS[self.name]
        clock = ui.time()
        afloat = y > sea-1.
        bob = .05*math.sin(clock*1.3) if afloat else 0.
        self.place = x, (sea if afloat else y)+bob, z, yaw
        model = "sub8" if self.name == "sub" and reached(session.world, 6, 1) else kind.model
        roll = .006*math.sin(clock*1.1)-self.swing*.03 if afloat else -self.swing*.02
        draws = [{"mesh": session.finale_meshes.mesh(ui, model), "at": self.place[:3], "params": params,
                  "turn": (yaw/math.tau, .004*math.sin(clock*.9) if afloat else 0., roll)}]
        return draws


class Helm(Controls):
    """Camera behind the vessels, and the body of the swimmer."""

    def view(self, session):
        story = session.world
        if not story.driving or story.over or session.scene:
            return super().view(session)
        x, y, z = session.position
        focus = x, y+1.4, z
        flat, yaw = math.cos(self.pitch), session.yaw
        way = -math.sin(yaw)*flat, .34-math.sin(self.pitch), -math.cos(yaw)*flat
        clear, wanted = 0., 9.5
        while clear < wanted and not session.campaign.solid(*(math.floor(a+b*(clear+.6)) for a, b in zip(focus, way))):
            clear += .25
        eye = tuple(a+b*max(2.5, clear) for a, b in zip(focus, way))
        sea = session.campaign.sea
        if y > sea-1.5:                      # the camera of a boat stays out of the water
            eye = eye[0], max(eye[1], sea+.7), eye[2]
        elif abs(eye[1]-sea) < .3:
            eye = eye[0], sea-.3, eye[2]
        ahead = self.facing(yaw)
        return eye, tuple(a+b*6 for a, b in zip(focus, ahead)), True

    def legs(self, ui, session):
        return [] if session.swimming else super().legs(ui, session)

    def avatar(self, ui, session):
        suited = session.world.index > 2 or session.world.index == 2 and session.world.step > 6
        meshes = session.finale_meshes
        x, y, z = session.position
        if session.swimming:
            pose = int(self.stride/math.tau*8+ui.time()*1.6) % 8
            under = y < session.campaign.sea-FLOAT-.4
            return [{"mesh": meshes.mesh(ui, f"{'diver' if suited else 'swimmer'}{pose}"), "at": (x, y+(1. if under else 1.18), z),
                     "turn": (session.yaw/math.tau, -.5*self.pitch/math.tau if under else -.04, 0.)}]
        draws = super().avatar(ui, session)
        if suited and session.world.index < 10:
            draws.append({"mesh": meshes.mesh(ui, "helmet"), "at": (x, y+self.lift, z), "turn": ((session.yaw+math.pi)/math.tau, 0, 0)})
        return draws


class Voyage(Expedition):
    fuel = False

    def __init__(self, plot, saved):
        super().__init__(plot, saved)
        self.speed = 0.
        self.follow()

    def follow(self):
        """Tell the world how far the story is."""
        self.campaign.progress = self.world.index, self.world.step
        self.campaign.climate = self.climate

    def progressed(self):
        before = self.world.index, self.world.step
        super().progressed()
        self.follow()
        if (self.world.index, self.world.step) != before and self.world.driving and craft(self.world) == "rover":
            self.world.driving = False

    # Swimming.
    @property
    def swimming(self):
        return not self.world.driving and self.campaign.swims(*self.position)

    def move(self, dx, dz):
        before = self.position[:]
        super().move(dx, dz)
        if self.position != before or not (dx or dz):
            return
        # From the shore or a dry room, a step into the water.
        x, y, z = self.position
        world = self.campaign
        for a, b in ((dx, dz), (dx, 0), (0, dz)):
            if (a or b) and world.swims(x+a, y, z+b) and world.free(x+a, y, z+b):
                self.position = [x+a, y, z+b]
                return
            if (a or b) and world.free(x+a, y, z+b) and world.wet(x+a, y-1.6, z+b) and world.free(x+a, y-1., z+b, .9):
                self.position = [x+a, max(y-1.6, min(y, world.sea-FLOAT)), z+b]
                return

    @property
    def powered(self):
        """Whether the vessel has a motor, and not a sail."""
        return craft(self.world) not in ("raft", "boat")

    def swim(self, ui, dx, dz, dt):
        if not self.swimming:
            return False
        world, (x, y, z) = self.campaign, self.position
        self.controls.lift = self.controls.speed_up = 0.
        pace = (FINS if reached(self.world, 2, 1) else SWIM)/4.25
        sn, cs, pitch = math.sin(self.yaw), math.cos(self.yaw), self.controls.pitch
        ahead = (dx*sn+dz*cs)*pace
        top = world.sea-FLOAT
        floating = y > top-.35
        way = ui.key_down("space")-(ui.key_down("c") or 0)+(ui.gamepad("a") or 0)
        dy = RISE*way*dt
        if not floating or pitch < -.45:
            dy += ahead*math.sin(pitch)
            flat = math.cos(pitch)
            dx, dz = dx-sn*(ahead/pace)*(1-flat), dz-cs*(ahead/pace)*(1-flat)
        elif not way:
            dy += (top-y)*min(1., 4*dt)
        dx, dz = dx*pace, dz*pace
        # A long frame is cut, for no wall to be crossed.
        steps = max(1, math.ceil(max(abs(dx), abs(dy), abs(dz))/.3))
        for _ in range(steps):
            x, y, z = self.glide(x, y, z, dx/steps, dy/steps, dz/steps, top)
            if not world.swims(x, y, z):
                break
        self.position = [x, y, z]
        return True

    def glide(self, x, y, z, dx, dy, dz, top):
        world, limit = self.campaign, self.campaign.size-3
        lifted = min(top, y+dy) if y <= top else y
        if world.free(x, lifted, z):
            y = lifted
        elif dy < 0 and world.free(x, float(math.floor(y)), z):
            y = max(lifted, float(math.floor(y)))
        for a, b in ((dx, 0.), (0., dz)):
            if not (a or b):
                continue
            c, d = max(3., min(limit, x+a)), max(3., min(limit, z+b))
            if world.free(c, y, d):
                x, z = c, d
                continue
            # Climb on a shore or a quay just above, or slide over a step of the bed.
            level = math.floor(y)+1
            for high in (level, level+1):
                if high <= world.sea+1.2 and world.free(c, float(high), d) and any(world.solid(i, high-1, j) for i, j in world.footprint(c, d)):
                    if world.free(x, float(high), z):
                        if high > top:
                            return c, float(high), d
                        y = min(float(high), y+.12)
                    break
        return x, y, z

    def breathe(self, dt):
        story, world = self.world, self.campaign
        x, y, z = self.position
        if story.driving or not self.swimming or y > world.sea-FLOAT-.35 or world.spring(x, y, z):
            self.air = min(100., self.air+45*dt)
            if not story.driving:
                self.shelter = list(self.position)
            return False
        self.air -= 100*dt/breath(story)
        if self.air > 0:
            return False
        self.air, self.position = 100., list(self.shelter)
        story.message = "Out of air: the lifeline brings you back to your last breath."
        return True

    # Vessels.
    def afloat(self, x, y, z, yaw, kind):
        """Whether the hull fits there."""
        world, sn, cs = self.campaign, math.sin(yaw), math.cos(yaw)
        low, high = (y-1.2, y+.9) if kind.dives else (y-.5, y+.9)
        for along in (-1., 0., 1.):
            for across in (-1., 0., 1.):
                a, b = along*kind.length, across*kind.width*(1. if along < 1 else .4)
                c, d = x+a*sn+b*cs, z+a*cs-b*sn
                if not (4 < c < world.size-4 and 4 < d < world.size-4):
                    return False
                if any(world.solid(math.floor(c), level, math.floor(d)) for level in range(math.floor(low), math.floor(high)+1)):
                    return False
        return True

    def drive(self, ui, dt):
        story = self.world
        if story.over:
            return super().drive(ui, dt)
        side, forward = self.controls.read(ui, self, dt)
        kind, world = CRAFTS[craft(story)], self.campaign
        x, y, z, yaw = story.rover
        side, forward = max(-1., min(1., side)), max(-1., min(1., forward))
        top = kind.fast if ui.key_down("shift") else kind.speed
        wanted = top*forward if forward > 0 else 4*forward
        self.speed += (wanted-self.speed)*min(1., (.9 if forward else .6)*dt*(1.6 if wanted*self.speed < 0 else 1.))
        turn = side*kind.turn*dt*min(1., .35+abs(self.speed)/5)*(-1 if self.speed < -.3 else 1)
        self.vehicles.swing += (side*min(1., abs(self.speed)/6)-self.vehicles.swing)*min(1., 3*dt)
        if turn and (self.afloat(x, y, z, yaw+turn, kind) or not self.afloat(x, y, z, yaw, kind)):
            yaw += turn
            self.yaw += turn
        if abs(self.speed) > 1.5 and abs(side) > .05:           # the camera comes back behind
            self.yaw += math.remainder(yaw-self.yaw, math.tau)*min(1., 1.2*dt)
        dx, dz = math.sin(yaw)*self.speed*dt, math.cos(yaw)*self.speed*dt
        dx, dz = self.whirl(x, z, dx, dz, dt)
        if kind.dives:
            rise = (ui.key_down("space") or 0)-(ui.key_down("c") or 0)
            low = DEEPER if reached(story, 6, 1) else DEEPEST+.4
            goal = min(world.sea, y+rise*4.2*dt)
            if goal < low and rise < 0:
                goal = min(y, low)
                if low > DEEPER:
                    story.message = "Too deep for this hull."
            if self.afloat(x, goal, z, yaw, kind):
                y = goal
        else:
            y = world.sea
        free = self.afloat(x, y, z, yaw, kind)
        for a, b in ((dx, dz), (dx, 0.), (0., dz)):
            if self.afloat(x+a, y, z+b, yaw, kind) or not free and world.wet(x+a, y-1, z+b):
                if (a, b) != (dx, dz):
                    self.speed *= max(0., 1-2.5*dt)
                x, z = x+a, z+b
                break
        else:
            if abs(self.speed) > 3:
                self.vehicles.heard.append(("bump", min(.7, abs(self.speed)/14), None))
            self.speed = 0.
        story.rover, self.position = [x, y, z, yaw % math.tau], [x, y, z]
        self.yaw %= math.tau
        self.controls.lift = 0.
        return True

    def whirl(self, x, z, dx, dz, dt):
        """Pull of the whirlpools of the present route, which throw the boat back to its last beacon."""
        task = self.world.current
        for a, _, b, radius in getattr(task, "dangers", ()):
            u, v = a+.5-x, b+.5-z
            away = math.hypot(u, v)
            if away < radius*1.5:
                pull = 7*(1-away/(radius*1.5))*dt/max(.1, away)
                dx, dz = dx+(u-.8*v)*pull, dz+(v+.8*u)*pull
            if away < radius*.45:
                back = task.points[task.passed-1] if task.passed else task.points[0]
                self.speed, self.world.message = 0., "The whirlpool throws you back to the last beacon."
                return back[0]+.5-x, back[2]+.5-z
        return dx, dz

    def ashore(self):
        """Closest quay or shore around the vessel, else the water beside it."""
        world, (x, y, z, yaw) = self.campaign, self.world.rover
        kind = CRAFTS[craft(self.world)]
        if y > world.sea-1.5:
            for away, a, b in sorted((math.hypot(a, b), a, b) for a in range(-5, 6) for b in range(-5, 6)):
                for level in (61, 60, 62):
                    c, d = math.floor(x)+a+.5, math.floor(z)+b+.5
                    if 1.6 < away < 5.4 and world.fits(world.footprint(c, d), level) and world.solid(math.floor(c), level-1, math.floor(d)):
                        return [c, float(level), d]
        for turn in (math.pi/2, -math.pi/2, 0., math.pi):
            for level in (min(y-.6, world.sea-FLOAT), y, y-1, y+1):
                reach = kind.length+.9 if turn in (0., math.pi) else kind.width+.9
                a, b = x+reach*math.sin(yaw+turn), z+reach*math.cos(yaw+turn)
                if level <= world.sea-FLOAT and world.free(a, level, b):
                    return [a, level, b]
        return [x, y, z]

    def interact(self, choice=None):
        story = self.world
        driving, rover = story.driving, story.rover and list(story.rover)
        done = super().interact(choice)
        if story.over:
            return done
        if driving and not story.driving and self.scene is None:
            story.rover, self.speed = rover, 0.
            self.position = self.ashore()
            self.air = 100.
        elif story.driving and not driving:
            self.position, self.yaw, self.speed = list(story.rover[:3]), story.rover[3], 0.
        elif not done and not driving and story.rover and math.dist(self.position, story.rover[:3]) < BOARD:
            story.driving, story.message = True, ""
            self.position, self.yaw, self.speed = list(story.rover[:3]), story.rover[3], 0.
            return True
        return done

    # Screen.
    def light(self, eye=None, clouds=None):
        """The units of the last number hold the dry room which is close, see drowned_shader.py."""
        x, y, z = eye or self.position
        near = 0
        if y < self.campaign.sea:
            away = {index: math.hypot(x-(box[0]+box[3])/2, z-(box[2]+box[5])/2) for index, box in enumerate(BOXES)
                    if self.campaign.progress >= drowned.ROOMS[index][2]}
            index = min(away, key=away.get)
            near = index+1 if away[index] < 45 else 0
        return x, y, z, min(.99, max(0., self.climate))+near

    def brush(self, ui, params, position=None):
        brush = super().brush(ui, params, position)
        brush.sea, brush.yaw = self.campaign.sea, self.yaw
        return brush

    def landscape(self, ui, center, params, brush, hurry=1.):
        self.follow()
        return super().landscape(ui, center, params, brush, hurry)

    def mark(self, draws, params, eye, focus):
        flat = math.hypot(focus[0]-eye[0], focus[2]-eye[2])
        turn = round(math.atan2(focus[0]-eye[0], focus[2]-eye[2]) % math.tau/math.tau*4096) % 4096
        slope = round((math.atan2(focus[1]-eye[1], flat)/math.pi+.5)*4095)
        view = f"#{turn >> 4:02x}{(turn & 15) << 4 | slope >> 8:02x}{slope & 255:02x}"
        ring = [max(0, min(255, round(a-b)+127)) for a, b in ((params[0], eye[0]), (params[2], eye[2]))]
        hidden = {self.mesh.far, self.finale_meshes.handles.get("skyline")}
        for draw in draws:
            if "soft" in draw:
                continue
            placed = "at" in draw
            draw["params"] = (*eye, params[3]+100*(not placed))
            alpha = draw.get("color", "")[7:]
            draw["color"] = (view if placed else f"#{ring[0]:02x}{ring[1]:02x}00" if draw["mesh"] in hidden else "#ffffff")+alpha

    def hint(self):
        text = super().hint()
        story = self.world
        if self.overlook:
            return text
        if self.swimming or story.driving and craft(story) == "sub":
            text = "  |  ".join(part for part in (text, tr("Space up / C down")) if part)
        return text


class Scenery:
    """Plants, distant buildings and springs of air."""

    def release(self, ui):
        pass

    def draws(self, ui, world, models, position, params):
        x, _, z = position
        result = [{"mesh": models.mesh(ui, "skyline"), "params": params}]
        for a, y, b, turn in LEANING:
            if math.hypot(a-x, b-z) < 330:
                result.append({"mesh": models.mesh(ui, "leaning"), "at": (a, y, b), "turn": (turn, 0, 0), "params": params})
        cx, cz = world.chunk(math.floor(x), math.floor(z))
        for a in range(cx-world.NEAR, cx+world.NEAR+1):
            for b in range(cz-world.NEAR, cz+world.NEAR+1):
                for kind, copies in world.copies((a, b)).items():
                    result.append({"mesh": models.mesh(ui, kind), "at": (a*world.CHUNK, drowned.GROUND, b*world.CHUNK),
                                   "transforms": copies, "still": True, "params": params})
        for a, b in drowned.SPRINGS:
            if math.hypot(a-x, b-z) < 70 and world.sea > drowned.elevation(a, b)+2:
                result.append({"mesh": models.mesh(ui, "air spring"), "at": (a+.5, drowned.elevation(a, b)+1, b+.5), "params": params})
        return result


# Leaning towers, outside of the walked streets.
LEANING = ((drowned.CITY[0]+46, RIVERBED, drowned.CITY[1]+38, .12), (drowned.CITY[0]-42, RIVERBED-1, drowned.CITY[1]-44, .6),
           (LANDING[0]-44, RIVERBED-2, LANDING[1]+34, .35))
