"""The journal, its photographs, the sounds and the hour of the shader."""
from array import array
from base64 import b64encode
from pathlib import Path
import json
import math
import sys
import unittest
import wave
import zlib
from unittest.mock import patch

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "packages"))

from mendlands.game import Game
from mendlands.journal import moments
from mendlands.land import here
from mendlands.nature import flourish
from mendlands.photos import COLORS, HIGH, KEPT, WIDE, PhotoCamera, Photos, opened
from mendlands.record import pack, unpack
from mendlands.sky import LEAN, NOON, light, night
from mendlands.sounds import CHOICES, LOOPS, MUSIC, SIDE, Sounds, heard_from
from mendlands.terrain import SUN
from mendlands.texts import TEXTS, translator
from test_windows import Pointer


class Saves:
    """Stands for the ui: its saves and its sounds."""

    def __init__(self):
        self.kept, self.heard, self.sides = {}, [], []
        self.pictures, self.drawn = set(), set()

    def saves(self, name):
        return [{"version": n} for n in sorted(self.kept.get(name, {}))]

    def load(self, name, version):
        return json.loads(self.kept[name][version])

    def save(self, name, value, version=None, label="", keep=0):
        kept = self.kept.setdefault(name, {})
        version = version or max(kept, default=0) + 1
        kept[version] = json.dumps(value)
        for old in sorted(kept)[:-keep] if keep else ():
            del kept[old]
        return version

    def save_picture(self, name, scene):
        if scene in self.drawn:
            self.pictures.add(name)
        return scene in self.drawn

    def delete_save(self, name, version=None):
        self.pictures.discard(name)

    def sound(self, file, volume=1., loop=False, pan=0., pitch=1.):
        self.sides.append((Path(file).stem, pan, pitch))
        self.heard.append((Path(file).stem, volume, loop))

    def stop_sound(self, file=None):
        self.heard.append(("stop", 0, False))


class JournalTest(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.world, self.camera, self.journal = self.game.world, self.game.camera, self.game.world.journal
        self.town = self.world.settlement
        self.camera.update(self.world.terrain, 1)
        self.game.nature.missing = self.game.nature.wanted = []

    def names(self, world=None):
        return [name for name, *_ in (world or self.world).journal.entries]

    def test_written_once(self):
        self.journal.watch(self.world)
        self.assertEqual(["arrival", "dry_hollow"], self.names())
        self.town.records["harvested"] = 5
        self.world.clock.tick += 720
        self.journal.watch(self.world)
        self.journal.watch(self.world)
        self.assertEqual("harvest", self.names()[-1])
        self.assertEqual(3, len(self.journal.entries))

    def test_views(self):
        """Every photograph can be taken, in the desert as in the forest, from above the ground."""
        for _ in range(2):
            for moment in moments():
                view = moment.view(self.town)
                self.assertEqual(5, len(view), moment.name)
                camera = PhotoCamera(self.world.terrain, *view)
                x, y, z = camera.eye
                self.assertGreater(y, self.world.terrain.ground(x, z) + 1, moment.name)
            flourish(self.town, count=60)

    def test_texts(self):
        for texts in TEXTS.values():
            for moment in moments():
                self.assertLess(len(texts[f"moment_{moment.name}"]), 40)
                self.assertLess(len(texts[f"moment_{moment.name}_more"]), 74)

    def test_saved(self):
        self.journal.book = 7
        self.journal.watch(self.world)
        saved = json.loads(json.dumps(pack(self.world, self.camera)))
        other = unpack(saved, self.camera)
        self.assertEqual((7, self.journal.entries), (other.journal.book, other.journal.entries))
        self.assertEqual([], other.journal.fresh)
        del saved["journal"]
        self.assertEqual(["arrival", "dry_hollow"], self.names(unpack(saved, self.camera)))

    def test_photographs(self):
        """The pictures are found again with their own game only, and go away with the oldest album."""
        ui, photos, game = Saves(), Photos(), self.game
        self.journal.watch(self.world)
        self.journal.book = photos.book = 7
        game.renderer.sky = game.renderer.country = 0           # ready
        game.prepare = lambda *_: []
        game.photograph = lambda ui, camera, name: ui.drawn.add(name)
        for _ in range(200):
            photos.step(ui, game)
        self.assertEqual([], self.journal.fresh)
        self.assertEqual({name: f"saved:mendlands_photo_7_{name}" for name in ("arrival", "dry_hollow")}, photos.taken)
        self.assertEqual({"mendlands_photo_7_arrival", "mendlands_photo_7_dry_hollow"}, ui.pictures)
        again = Photos()
        again.find(ui, 7)
        self.assertEqual(photos.taken, again.taken)
        again.find(ui, 8)
        self.assertEqual({}, again.taken)
        for book in range(8, 8 + KEPT):
            other = Photos()
            other.find(ui, book)
            other.taken = {"arrival": other.file("arrival")}
            ui.pictures.add(f"mendlands_photo_{book}_arrival")
            other.keep(ui, "")
        self.assertEqual({f"mendlands_photo_{book}_arrival" for book in range(8, 8 + KEPT)}, ui.pictures)

    def test_no_picture(self):
        """The game goes on when the graphics card or the disk gives nothing."""
        ui, photos = Saves(), Photos()
        self.journal.watch(self.world)
        self.journal.book = photos.book = 7
        self.game.renderer.sky = self.game.renderer.country = 0
        self.game.prepare = self.game.photograph = lambda *_: []
        for _ in range(400):
            photos.step(ui, self.game)
        self.assertEqual(([], {}), (self.journal.fresh, photos.taken))

    def test_old_photographs(self):
        """Those of the first games, with 256 colours, are still there, and stay when others come."""
        old = bytes(range(256)) * 3 + bytes(n % COLORS for n in range(WIDE * HIGH))
        ui = Saves()
        ui.save("mendlands_album", {"book": 7, "photos": {"arrival": b64encode(zlib.compress(old)).decode()}})
        photos = Photos()
        photos.find(ui, 7)
        self.assertEqual({"arrival": old}, photos.taken)
        palette, numbers = opened(old)
        self.assertEqual((COLORS, WIDE * HIGH), (len(palette), len(numbers)))
        photos.taken["spring"] = photos.file("spring")
        photos.keep(ui, "")
        again = Photos()
        again.find(ui, 7)
        self.assertEqual(photos.taken, again.taken)

    def test_window(self):
        self.journal.watch(self.world)
        self.game.open_page("journal")
        self.assertIs(self.journal, self.game.opened)
        window = self.game.windows["journal"]
        for language in TEXTS:
            ui = Pointer(1, 1, 757)
            self.assertTrue(window.draw(ui, translator(language), self.game, self.journal, 757 / 600))
            self.assertIn(TEXTS[language]["moment_dry_hollow"], ui.texts)
        view = self.journal.entries[0][2]
        self.game.stand(*view)
        x, z = self.camera.beside(*view[:3], self.game.aside)
        self.assertEqual((x, z), (self.camera.x, self.camera.z))

    # --- hour

    def test_hour(self):
        """The direction of the light hides the hour and the weather, and hardly moves."""
        for hour in (0, 5.5, 12, 19.25, 23.9):
            for cover in (0, .5, 1, 2):
                x, y, z = light(hour, cover)
                self.assertAlmostEqual(1, x * x + y * y + z * z)
                self.assertLess(math.dist((x, y, z), SUN), 1.5 * LEAN)
                self.assertAlmostEqual(hour, ((math.asin(y) - math.asin(SUN[1])) / LEAN - .1) / .8 * 24, places=4)
                self.assertAlmostEqual(cover, ((math.atan2(x, z) - math.atan2(SUN[0], SUN[2])) / LEAN - .1) / .8 * 2, places=4)
        self.assertEqual((0, 1), (night(NOON), night(1)))

    # --- sounds

    def test_files(self):
        """Every sound is there, neither silent nor clipped, and a loop has no jump at its seam."""
        folder = ROOT / "assets/sounds"
        names = [*LOOPS, *MUSIC.values(), "moment", "mission", "alert", "owl", "splash", "saw", "pump", "rope"]
        names += [f"{name}_{n}" for name, many in (("bird", 4), ("frog", 2), ("shovel", 2), ("hammer", 2), ("clink", 2)) for n in range(1, many + 1)]
        for name in names:
            with wave.open(str(folder / f"{name}.wav")) as file:
                samples = array("h", file.readframes(file.getnframes()))
            top = max(map(abs, samples))
            self.assertTrue(10000 < top < 32700, name)
            if name in LOOPS:
                steps = [abs(a - b) for a, b in zip(samples, samples[1:])]
                self.assertLessEqual(abs(samples[0] - samples[-1]), max(steps), name)

    def test_heard(self):
        """The wind alone in the desert, then what lives; nothing when it is cut."""
        sounds, ui = Sounds(True), Saves()
        self.camera.distance = self.camera.wanted = 30.
        first = sounds.ambience(self.town, self.camera, 12)
        self.assertEqual({"wind"}, {name for name, level in first.items() if level > 0} - {"fire"})
        flourish(self.town, count=80)
        self.town.animals.count.update(insects=40, birds=20, frogs=8)
        self.camera.x, self.camera.z = 150., 80.
        by_day, by_night = (sounds.ambience(self.town, self.camera, hour) for hour in (12, 0))
        self.assertGreater(by_day["insects"], by_day["crickets"])
        self.assertGreater(by_night["crickets"], by_night["insects"])
        self.assertLess(by_day["wind"], first["wind"] + .05)
        for _ in range(1200):
            sounds.frame(ui, self.town, self.camera, 12, 1 / 30, False)
        names = {name for name, *_ in ui.heard}
        self.assertTrue({"wind", "insects"} <= names)
        self.assertTrue(any(name.startswith("bird") for name in names))
        self.assertTrue(all(0 <= volume <= 1 for _, volume, _ in ui.heard))
        sounds.choose(CHOICES[-1])
        ui.heard.clear()
        for _ in range(60):
            sounds.frame(ui, self.town, self.camera, 12, 1 / 30, False)
        self.assertEqual([("stop", 0, False)], ui.heard)

    def test_sides(self):
        """A sound is on the side of the picture where it is made, and weaker behind the eye."""
        camera, (x, y, z) = self.camera, self.camera.eye
        camera.yaw = 0.
        x, y, z = camera.eye
        right, left, ahead, behind = (heard_from(camera, (x + a, y, z + b)) for a, b in ((20, 0), (-20, 0), (0, 20), (0, -20)))
        self.assertAlmostEqual(SIDE, right[0], 2)
        self.assertAlmostEqual(-SIDE, left[0], 2)
        self.assertAlmostEqual(0, ahead[0])
        self.assertEqual(1, ahead[1])
        self.assertLess(behind[1], .7)
        self.assertLess(abs(heard_from(camera, (x + .2, y, z))[0]), .2)
        # what is on the right of the picture is on the right of the ear, whatever the direction
        for yaw in (.7, 2.5, 4.):
            camera.yaw = yaw
            x, y, z = camera.eye
            self.assertGreater(heard_from(camera, (x + 9 * math.cos(yaw), y, z - 9 * math.sin(yaw)))[0], .7)

    def test_places(self):
        """The fire turns around the ear with the view; the birds are heard from where they are; the wind is everywhere."""
        sounds, ui = Sounds(True), Saves()
        self.camera.x, self.camera.z = here.FIRE[0] - 6, here.FIRE[1]
        self.camera.distance, self.camera.pitch, self.camera.yaw = 6., .2, 0.
        self.town.animals.count.update(birds=20)
        at = self.camera.eye[0] - 30, self.camera.eye[1], self.camera.eye[2]
        sounds.whereabouts = lambda name, n: at
        with patch.object(type(self.town), "fire", 1.):
            for _ in range(900):
                sounds.frame(ui, self.town, self.camera, 12, 1 / 30, False)
        found = {}
        for name, pan, pitch in ui.sides:
            found.setdefault(name.split("_")[0], []).append((pan, pitch))
        self.assertGreater(found["fire"][-1][0], .3)
        self.assertTrue(all(pan < -.7 for pan, _ in found["bird"]))
        self.assertGreater(len({pitch for _, pitch in found["bird"]}), 1)
        self.assertEqual({(0., 1.)}, set(found["wind"]))

    def test_silent_probes(self):
        sounds, ui = self.game.sounds, Saves()
        sounds.frame(ui, self.town, self.camera, 12, 1., False)
        sounds.sign(ui, "mission")
        self.assertEqual([], ui.heard)


if __name__ == "__main__":
    unittest.main()
