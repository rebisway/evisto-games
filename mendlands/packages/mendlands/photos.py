"""The photographs of the journal: a small picture of the scene, read back from the graphics card, then kept with 256 colours
in a save of its own."""
from base64 import b64decode, b64encode
from collections import Counter
import math
import time
import zlib

from .camera import Camera

NAME = "mendlands_photo"            # of the pass
SAVE = "mendlands_album"            # of the saves
WIDE, HIGH = 320, 180               # pixels
BATCH = 10000                       # pixels read in a frame
SETTLED = 24                        # frames before a photograph is taken, for the models to come
LONGEST = 400                       # the same at most
KEPT = 3                            # albums
COLORS = 256                        # of a photograph
PLACES = [((i + .5) / WIDE, (j + .5) / HIGH) for j in range(HIGH) for i in range(WIDE)]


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


def quantized(pixels):
    """256 colours well chosen for a list of (r, g, b, a) between 0 and 1: their 768 bytes, then the number of one for each pixel, row by row."""
    keys = [int(31.99 * min(1., max(0., r))) << 10 | int(31.99 * min(1., max(0., g))) << 5 | int(31.99 * min(1., max(0., b))) for r, g, b, _ in pixels]
    # the boxes of colours which hold the most, and the widest ones, are cut in two in their middle
    boxes = [[(key >> 10, key >> 5 & 31, key & 31, count) for key, count in Counter(keys).items()]]
    sizes = [weight(boxes[0])]
    while len(boxes) < COLORS and max(sizes)[0] > 0:
        n = max(range(len(boxes)), key=lambda n: sizes[n])
        box, axis = boxes[n], sizes[n][1]
        box.sort(key=lambda color: color[axis])
        half, seen, cut = sum(color[3] for color in box) / 2, 0, 1
        for cut, color in enumerate(box[:-1], 1):
            seen += color[3]
            if seen >= half:
                break
        boxes[n:n + 1] = box[:cut], box[cut:]
        sizes[n:n + 1] = weight(boxes[n]), weight(boxes[n + 1])
    numbers, palette = {}, bytearray()
    for n, box in enumerate(boxes):
        many = sum(color[3] for color in box)
        palette.extend(round(255 / 31 * sum(color[axis] * color[3] for color in box) / many) for axis in range(3))
        for r, g, b, _ in box:
            numbers[r << 10 | g << 5 | b] = n
    return bytes(palette).ljust(3 * COLORS, b"\0") + bytes(numbers[key] for key in keys)


def weight(box):
    """(how much a box of colours needs to be cut, along which axis)"""
    if len(box) < 2:
        return 0, 0
    wide, axis = max((max(color[axis] for color in box) - min(color[axis] for color in box), axis) for axis in range(3))
    return wide * math.sqrt(sum(color[3] for color in box)), axis


def opened(photo):
    """(palette, numbers of its colours) for ui.cells."""
    return [f"#{photo[n]:02X}{photo[n + 1]:02X}{photo[n + 2]:02X}" for n in range(0, 3 * COLORS, 3)], photo[3 * COLORS:]


class Photos:
    def __init__(self):
        self.forget()

    def forget(self):
        self.taken = {}             # by name of the moment, see quantized()
        self.version = None         # of the album in the saves
        self.book = None
        self.waiting = 0            # frames
        self.busy = False           # models are still to come
        self.reading = None         # name, and what is read of it so far

    def pause(self):
        """The scene is not drawn any more: a photograph which was being read is taken again later."""
        self.reading, self.waiting = None, 0

    def find(self, ui, book):
        """The album of a game which goes on."""
        self.forget()
        self.book = book
        try:
            for saved in reversed(ui.saves(SAVE)):
                album = ui.load(SAVE, saved["version"])
                if album["book"] == book:
                    self.version = saved["version"]
                    self.taken = {name: zlib.decompress(b64decode(data)) for name, data in album["photos"].items()}
                    self.taken = {name: data for name, data in self.taken.items() if len(data) == 3 * COLORS + WIDE * HIGH}
                    return
        except (ValueError, KeyError, TypeError, AttributeError, zlib.error):
            self.taken = {}

    def keep(self, ui, label):
        album = {"book": self.book, "photos": {name: b64encode(zlib.compress(data)).decode() for name, data in self.taken.items()}}
        try:
            self.version = ui.save(SAVE, album, version=self.version, label=label, keep=KEPT)
        except ValueError:
            pass                    # the game itself tells that nothing is saved

    def step(self, ui, game):
        """Take the next photograph, a piece in each frame. The scene is drawn a second time for it, once."""
        journal = game.world.journal
        if not journal.book:
            journal.book = self.book = int(time.time())
            journal.watch(game.world)
        if self.reading is None:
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
            self.reading, self.waiting = (name, []), 0
            return
        name, pixels = self.reading
        found = ui.read(NAME, PLACES[len(pixels):len(pixels) + BATCH])
        if not found:
            self.waiting += 1
            if self.waiting > 30:       # the graphics card gives nothing back: go on without a picture
                self.reading = None
                journal.fresh.remove(name)
            return
        pixels += found
        if len(pixels) >= WIDE * HIGH:
            self.taken[name], self.reading, self.waiting = quantized(pixels), None, 0
            journal.fresh.remove(name)
            self.keep(ui, game.when(lambda key, *values: "{0} {1:02d}:{2:02d}".format(*values) if values else ""))
