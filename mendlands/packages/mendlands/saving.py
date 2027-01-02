"""The game is saved by itself while it is played, and goes on from there the next time."""
from .clock import TICKS_PER_DAY
from .land import LANDS
from .record import pack, unpack

NAME = "mendlands"
EVERY = 10.                     # seconds between two writings of the current version
VERSION_TICKS = 2 * TICKS_PER_DAY       # time of the game after which a new version begins
KEPT = 14                       # versions of each land


def name_of(land):
    """Name of the saves of a land. The first one came before the others."""
    return NAME if land == LANDS[0] else f"{NAME}_{land}"


class Saving:
    def __init__(self):
        self.version = None     # the one written again and again, None to begin another
        self.began = 0          # its first tick
        self.waited = 0.
        self.last = None        # what it holds
        self.failed = False     # the last writing

    def resume(self, ui, camera):
        """The world of the newest version which can be read, whatever its land, or None. The others are never written over."""
        found = self.versions(ui)
        if found is None:
            self.failed = True
            return None
        last = {}
        for saved in found:
            last.setdefault(saved["land"], saved["version"])
        return next(filter(None, (self.open(ui, saved["version"], camera, saved["version"] == last[saved["land"]], saved["land"]) for saved in found)), None)

    def open(self, ui, version, camera, newest, land=LANDS[0]):
        """The world of a version, or None when it cannot be read. The game then goes on in the newest one, or in another one after it."""
        try:
            saved = ui.load(name_of(land), version)
            world = unpack(saved, camera)
        except (ValueError, KeyError, TypeError):
            return None
        self.waited = 0.
        if newest:
            self.version, self.last = version, saved
            self.began = saved.get("began", world.clock.tick)
        else:
            self.version, self.last, self.began = None, None, world.clock.tick
        return world

    @staticmethod
    def versions(ui):
        """[{"version", "label", "time", "land"}] of the games which are kept, the newest first, or None when nothing can be saved."""
        try:
            found = [{**saved, "land": land} for land in LANDS for saved in ui.saves(name_of(land))[::-1]]
        except ValueError:      # the presentation has no file yet
            return None
        return sorted(found, key=lambda saved: -saved.get("time", 0))

    def begin(self, tick):
        """Leave the current version as it is: the game goes to a new one from its next writing."""
        self.version, self.began, self.waited = None, tick, EVERY

    def keep(self, ui, world, camera, label):
        """Write the game now, then leave this version as it is."""
        self.waited = EVERY
        self.watch(ui, world, camera, 0., label)
        self.begin(world.clock.tick)

    def watch(self, ui, world, camera, dt, label):
        """Write the game from time to time, when something has changed."""
        self.waited += dt
        if self.waited < EVERY:
            return
        self.waited = 0.
        if world.clock.tick - self.began >= VERSION_TICKS:
            self.begin(world.clock.tick)
            self.waited = 0.
        state = {**pack(world, camera), "began": self.began}
        if state == self.last and self.version:
            return
        try:
            self.version = ui.save(name_of(world.land), state, version=self.version, label=label, keep=KEPT)
            self.last, self.failed = state, False
        except ValueError:
            self.failed = True
