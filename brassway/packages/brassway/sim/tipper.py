"""The tipping skip of the station: its balls run down a chute into a trough, which a hoist lifts and pours
back. No dependency on `ui`: only where every moving part stands, the balls are left to the physics."""
import math

X = 4.2                         # line of the installation, along z
SKIP = (X, 0.95, 10.8)          # front bottom edge of the skip, which it tips about
TROUGH = (X, 0.45, 12.38)       # near top edge of the trough at rest
POUR = (X, 1.55, 10.55)         # the same edge over the skip
CHUTE = ((10.82, 0.9), (12.34, 0.56))       # (z, y) of its two ends
TIP, POURED = 0.75, -1.9        # rad of the skip and of the trough when emptying
DUMP_TIME, RELOAD_TIME = 8., 13.
# Box around the installation which the reticle answers to
TIPPER_BOX = ((X - 0.4, 0., 10.1), (X + 0.4, 1.3, 13.1))


def ease(t, start, end):
    """0 before `start`, 1 after `end`, smooth in between."""
    u = min(1., max(0., (t - start) / (end - start)))
    return u * u * (3. - 2. * u)


class Tipper:
    def __init__(self):
        self.loaded = True          # the balls are in the skip, otherwise in the trough
        self.time = None            # seconds into the move under way, None at rest
        self.moved = False          # the balls have to be put back where `loaded` says

    @property
    def busy(self):
        return self.time is not None

    def start(self):
        """Dumps a loaded skip, otherwise brings the balls back. False while moving."""
        if self.busy:
            return False
        self.time = 0.
        return True

    def step(self, dt):
        if not self.busy:
            return
        self.time += dt
        if self.time >= (DUMP_TIME if self.loaded else RELOAD_TIME):
            self.time, self.loaded = None, not self.loaded

    def skip(self):
        """Angle of the skip about x."""
        if not (self.busy and self.loaded):
            return 0.
        return TIP * (ease(self.time, 0., 2.) - ease(self.time, 6., DUMP_TIME))

    def trough(self):
        """((x, y, z) of its near edge, angle about x)."""
        if not self.busy or self.loaded:
            return TROUGH, 0.
        t = self.time
        up = ease(t, 0., 2.5) - ease(t, 10.5, RELOAD_TIME)
        over = ease(t, 2.5, 5.) - ease(t, 8.5, 10.5)
        tilt = POURED * (ease(t, 5., 7.) - ease(t, 7.5, 8.5))
        return (X, TROUGH[1] + (POUR[1] - TROUGH[1]) * up, TROUGH[2] + (POUR[2] - TROUGH[2]) * over), tilt
