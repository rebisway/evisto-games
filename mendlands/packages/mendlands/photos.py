"""The photographs of the journal: a small picture of the scene, kept beside the saves by ui.save_picture. Those of the first games
had 256 colours, in a save of their own: they are still shown."""
from base64 import b64decode
import math
import time
import zlib

from .camera import Camera

NAME = "mendlands_photo"            # of the pass
SAVE = "mendlands_album"            # of the saves
PICTURE = "mendlands_photo_{0}_{1}"  # of the pictures: number of the game, then name of the moment
WIDE, HIGH = 320, 180               # pixels of an old one, and the shape of them all
SETTLED = 24                        # frames before a photograph is taken, for the models to come
LONGEST = 400                       # the same at most
TRIES = 30                          # frames after which one goes on without a picture
KEPT = 10                           # albums
COLORS = 256                        # of an old photograph


class PhotoCamera(Camera):
    """An eye at a place which was chosen once and for all."""

    def __init__(self, terrain, x, z, away, yaw, pitch):
        super().__init__(x, z)
        self.yaw, self.pitch, self.distance = math.radians(yaw) % math.tau, math.radians(pitch), away
        self.wanted, self.y = away, terrain.height(x, z)
        a, _, b = self.eye_from(-math.inf)
        self.floor = terrain.ground(a, b) + 1.4

    def eye_from(self, floor):
        self.floor = floor
        return self.eye


def opened(photo):
    """(palette, numbers of its colours) of an old photograph, for ui.cells: 768 bytes, then the number of a colour for each pixel."""
    return [f"#{photo[n]:02X}{photo[n + 1]:02X}{photo[n + 2]:02X}" for n in range(0, 3 * COLORS, 3)], photo[3 * COLORS:]


class Frame:
    """A photograph on show on a canvas."""

    def __init__(self):
        self.photo = self.colors = None

    def draw(self, ui, photo, low, high):
        """Between two corners. False when its file is not there any more."""
        if isinstance(photo, str):
            try:
                ui.sprite(photo, ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2), width=high[0] - low[0], height=high[1] - low[1])
            except ValueError:
                return False
            return True
        if self.photo is not photo:
            self.photo, self.colors = photo, opened(photo)
        ui.cells(self.colors[1], WIDE, self.colors[0], low=low, high=high)
        return True


class Photos:
    def __init__(self):
        self.forget()

    def forget(self):
        self.taken = {}             # by name of the moment: a file for ui.sprite, or the bytes of an old one
        self.old = {}               # the photographs with 256 colours, as they were saved
        self.version = None         # of the album in the saves
        self.book = None
        self.waiting = 0            # frames
        self.busy = False           # models are still to come
        self.drawn = None           # name of the one which is drawn, not kept yet

    def pause(self):
        """The scene is not drawn any more: a photograph which was not kept is taken again later."""
        self.drawn, self.waiting = None, 0

    def find(self, ui, book):
        """The album of a game which goes on."""
        self.forget()
        self.book = book
        try:
            for saved in reversed(ui.saves(SAVE)):
                album = ui.load(SAVE, saved["version"])
                if album["book"] == book:
                    self.version = saved["version"]
                    self.old = album.get("photos", {})
                    taken = {name: zlib.decompress(b64decode(data)) for name, data in self.old.items()}
                    self.taken = {name: data for name, data in taken.items() if len(data) == 3 * COLORS + WIDE * HIGH}
                    self.taken |= {name: self.file(name) for name in album.get("pictures", ())}
                    return
        except (ValueError, KeyError, TypeError, AttributeError, zlib.error):
            self.taken = {}

    def file(self, name):
        return "saved:" + PICTURE.format(self.book, name)

    def keep(self, ui, label):
        """Write which pictures there are. The oldest album goes away with its own when there are too many."""
        album = {"book": self.book, "photos": self.old, "pictures": [name for name, photo in self.taken.items() if isinstance(photo, str)]}
        try:
            albums = ui.saves(SAVE)
            if self.version is None and len(albums) >= KEPT:
                gone = ui.load(SAVE, albums[0]["version"])
                for name in gone.get("pictures", ()):
                    ui.delete_save(PICTURE.format(gone["book"], name))
            self.version = ui.save(SAVE, album, version=self.version, label=label, keep=KEPT)
        except ValueError:
            pass                    # the game itself tells that nothing is saved

    def step(self, ui, game):
        """Take the next photograph. The scene is drawn a second time for it, once."""
        journal = game.world.journal
        if not journal.book:
            journal.book = self.book = int(time.time())
            journal.watch(game.world)
        if self.drawn is None:
            if not journal.fresh:
                return
            if not game.renderer.ready:
                return
            self.waiting += 1
            name = journal.fresh[0]
            camera = PhotoCamera(game.world.terrain, *next(view for entry, _, view in journal.entries if entry == name))
            if self.waiting < SETTLED:
                if self.waiting % 2:        # the models and the meadow around it are asked for
                    game.prepare(ui, camera)
                    self.busy = bool(game.nature.missing or game.nature.wanted)
                return
            if self.busy and self.waiting < LONGEST:
                self.waiting += 1
                game.prepare(ui, camera)
                self.busy = bool(game.nature.missing or game.nature.wanted)
                return
            game.photograph(ui, camera, NAME)
            self.drawn, self.waiting = name, 0
            return
        self.waiting += 1
        name = self.drawn
        try:
            kept = ui.save_picture(PICTURE.format(self.book, name), NAME)
        except ValueError:          # nothing can be written: the game itself tells it
            kept, self.waiting = False, TRIES
        if not kept and self.waiting < TRIES:
            return
        self.drawn, self.waiting = None, 0
        journal.fresh.remove(name)
        if kept:
            self.taken[name] = self.file(name)
            self.keep(ui, game.when(lambda key, *values: "{0} {1:02d}:{2:02d}".format(*values) if values else ""))
