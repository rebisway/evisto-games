"""Player controls and camera, matching those of the first Wildlands."""

import math

from .hotbar import SLOT_KEYS
from .world import WATER

EYE = 1.57
PITCH_LIMIT = 1.47
MOUSE_SPEED = .0024
WALK, RUN = 4.25, 6.
GRAVITY, JUMP_SPEED = 19., 7.
INVITED = 8.                 # seconds the player is told how to use the mouse, unless it is done before
STICK = .3                   # the feet follow a floor which moves less than this in a frame


class Controls:
    def __init__(self, pitch=-.06, third_person=False):
        self.pitch = max(-PITCH_LIMIT, min(PITCH_LIMIT, float(pitch)))
        self.third_person = bool(third_person)
        self.glide = 0.          # blocks still to walk for the mouse wheel
        self.lift = self.speed_up = 0.
        self.floor = 0.          # height of what carries the player above the blocks, see footing.py
        self.stride = self.activity = 0.
        self.captured = False
        self.free = None         # time when the player was first told
        self.used = False        # it has turned the view once
        self.buttons = [False, False]
        self.pads = set()

    def pressed(self, ui):
        """Gamepad buttons that went down during this frame."""
        down = {name for name in ("a", "right_thumb", "left_trigger", "right_trigger")
                if (ui.gamepad(name) or 0) > .55}
        press, self.pads = down-self.pads, down
        return press

    @staticmethod
    def axis(ui, name):
        value = ui.gamepad(name) or 0
        return 0. if abs(value) < .17 else math.copysign((abs(value)-.17)/.83, value)

    def look(self, session, dx, dy):
        session.yaw = (session.yaw+dx) % math.tau
        self.pitch = max(-PITCH_LIMIT, min(PITCH_LIMIT, self.pitch+dy))

    def read(self, ui, session, dt):
        """Look around. Return the sideways and forward commands, from -1 to 1."""
        held = ui.key_down
        self.look(session,
                  ((held("right")-held("left"))*1.65+self.axis(ui, "right_x")*2.25)*dt,
                  ((held("up")-held("down"))*1.35+self.axis(ui, "right_y")*1.65)*dt)
        side = held("d")-(held("a") or held("q"))+self.axis(ui, "left_x")
        forward = (held("w") or held("z"))-held("s")+self.axis(ui, "left_y")
        return side, forward

    def move(self, ui, session, dt, flying):
        """Read keys, wheel and sticks. Return the world displacement of this frame."""
        held = ui.key_down
        side, forward = self.read(ui, session, dt)
        speed = RUN if held("shift") else WALK
        journey = getattr(session, "journey", None)
        if journey and journey.complete:
            speed *= 1.25       # reward of the secrets
        # One notch of the wheel is one block, walked at the usual pace.
        self.glide = max(-6, min(6, self.glide+(0 if session.site() else ui.wheel())))         # which chooses the pieces of a site
        if self.glide:
            step = min(abs(self.glide), speed*dt)
            if not forward:
                forward = math.copysign(1, self.glide)
            self.glide = math.copysign(abs(self.glide)-step, self.glide) if abs(self.glide) > step else 0.
        step = speed*dt/max(1, math.hypot(side, forward))
        sn, cs = math.sin(session.yaw), math.cos(session.yaw)
        return (sn*forward+cs*side)*step, (cs*forward-sn*side)*step

    @property
    def airborne(self):
        return self.lift > self.floor

    def jump(self, wanted, dt, floor=0.):
        """A hop above the ground height; it does not climb over blocks. `floor` is the top of a crate or a platform."""
        if not self.speed_up and abs(self.lift-floor) < STICK:       # carried up or down
            self.lift = floor
        self.floor = floor
        if wanted and not self.airborne:
            self.speed_up = JUMP_SPEED
        if self.airborne or self.speed_up > 0:
            self.speed_up -= GRAVITY*dt
            self.lift = max(floor, self.lift+self.speed_up*dt)
            if not self.airborne:
                self.speed_up = 0.

    def animate(self, distance, dt):
        self.stride = (self.stride+distance*5.2) % math.tau
        self.activity += (min(1., distance/max(dt, .001)/3.2)-self.activity)*min(1., 12*dt)

    def scene(self, ui, draws, allowed, patient=False, **kwargs):
        """The 3D view, where a click has the mouse turn the view. `patient`: the message stays until this is done once."""
        free = bool(allowed and ui.active() and not self.captured)
        ui.scene3d(draws, hover=free, **kwargs)
        if not free:
            return
        ui.capture_mouse(True)          # goes on in capture(), under the view
        if self.free is None:
            self.free = ui.time()
        if not self.used and (patient or ui.time()-self.free < INVITED):
            ui.toast("Click in the picture to look around with the mouse", .4)

    def capture(self, ui, session, enabled):
        """Call inside a canvas opened with mouse=True. Return (left, right) new clicks.
        While the commands are shown, a captured mouse is kept for later and does nothing."""
        state = ui.capture_mouse(enabled)
        had, self.captured = self.captured, state is not None
        if self.captured and not had:
            if not self.used:
                ui.toast("The mouse turns the view. Esc sets it free.", 4)
            self.used = True
        if state is None or session.show_help:
            self.buttons = [False, False] if state is None else list(state[2:])
            return False, False
        dx, dy, left, right = state
        self.look(session, dx*MOUSE_SPEED, dy*MOUSE_SPEED)
        clicks = (had and left and not self.buttons[0], had and right and not self.buttons[1])
        self.buttons = [left, right]
        return clicks

    def facing(self, yaw):
        flat = math.cos(self.pitch)
        return math.sin(yaw)*flat, math.sin(self.pitch), math.cos(yaw)*flat

    def trace(self, session, reach=6.):
        """Return (block aimed at, free cell before it, point hit), or three None."""
        x, y, z = session.position
        eyes, forward = (x, y+EYE+self.lift, z), self.facing(session.yaw)
        previous = None
        for i in range(1, int(reach*25)):
            point = tuple(a+b*i*.04 for a, b in zip(eyes, forward))
            cell = tuple(math.floor(v) for v in point)
            if session.campaign.block(*cell) not in (None, WATER):
                return cell, previous, point
            previous = cell
        return None, None, None

    def view(self, session):
        """Return eye, aim point and whether there is room to draw the player."""
        campaign = session.campaign
        block = (campaign.block if campaign else
                 lambda x, y, z: session.world.blocks.get((x, y, z)))

        def solid(x, y, z):
            return block(x, y, z) not in (None, WATER)

        x, y, z = session.position
        eyes = (x, y+EYE+self.lift, z)
        forward = self.facing(session.yaw)
        # Distance to the first block in sight, up to 12.
        aim = next((i*.1 for i in range(2, 120)
                    if solid(*(math.floor(a+b*i*.1) for a, b in zip(eyes, forward)))), 12.)
        focus = tuple(a+b*aim for a, b in zip(eyes, forward))
        if not self.third_person:
            return eyes, focus, False
        sn, cs = math.sin(session.yaw), math.cos(session.yaw)
        offset = (1.32*cs-4.1*sn, max(.62, .85-2.5*forward[1]), -1.32*sn-4.1*cs)
        length = math.sqrt(sum(v*v for v in offset))
        steps = math.ceil(length/.10)
        # Pull the camera in front of the first obstacle behind the shoulder.
        clear = 0
        for step in range(1, steps+1):
            point = [a+b*step/steps for a, b in zip(eyes, offset)]
            cells = [range(math.floor(v-.32), math.floor(v+.32)+1) for v in point]
            if any(solid(a, b, c) for a in cells[0] for b in cells[1] for c in cells[2]):
                break
            clear = step
        if clear/steps*length < 1.5:
            return eyes, focus, False
        return tuple(a+b*clear/steps for a, b in zip(eyes, offset)), focus, True

    def pace(self):
        """Swing and pace of the legs."""
        if self.airborne:
            return 0., 0.
        return math.sin(self.stride)*self.activity*.1, math.cos(self.stride)*self.activity

    def legs(self, ui, session):
        """The legs of the player, seen from the eyes when looking down."""
        if self.third_person or self.pitch > -.3:
            return []
        x, y, z = session.position
        # A little behind the eyes, as under a leaning head.
        base = (x-.16*math.sin(session.yaw), y+self.lift, z-.16*math.cos(session.yaw))
        gait, step = self.pace()
        # Without the rest of the body, their shadow would look wrong.
        return [{**draw, "shadow": False}
                for draw in session.finale_meshes.legs(ui, base, gait, session.yaw+math.pi, step)]

    def avatar(self, ui, session):
        """Scene draws of the player seen from behind, with the equipped tool."""
        yaw = session.yaw+math.pi        # the actor mesh faces -z
        x, y, z = session.position
        base = (x, y+self.lift, z)
        gait, step = self.pace()
        draws = session.finale_meshes.person(ui, base, gait, yaw=yaw, step=step)
        item = session.hotbar.held_item(session)
        if item and item != "hand":
            sn, cs = math.sin(yaw), math.cos(yaw)
            at = (x-.44*cs-.2*sn, base[1]+.95, z+.44*sn-.2*cs)
            draws.append({"mesh": session.hotbar.mesh(ui, item), "at": at, "scale": .42,
                          "turn": (session.yaw/math.tau-.12, .06, -.07)})
        return draws
