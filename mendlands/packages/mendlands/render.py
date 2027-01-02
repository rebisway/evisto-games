"""Drawing of the map: relief by chunks, marks of the cells, and what is under the pointer."""
from array import array
import math
import time

from .copies import Copies
from .details import LIGHTS, STONE, TUFT, scatter, stone, tuft
from .flora import GROUND
from .land import here
from .light import light_chunk
from .meshes import HORIZON, around, chunk, dome, rough_chunk
from .pond import WIDE
from .shader import CELLS, SHADER, TEXELS
from .shader_animals import ANIMAL_SHADE, FRAMES
from .shader_fire import fire
from .shader_nature import nature
from .shader_people import BONES, SHADE
from .shader_wind import WIND
from .sky import LEAN, light as slanted
from .shadows import SHADOW
from .shapes import PAINTS
from .terrain import CHUNK, SUN

WORK = .005         # seconds given to the relief in a frame; a piece of work is never cut
BLOCK = 2           # chunks along the side of a block, whose objects are drawn together
PLAIN = {STONE: 230., TUFT: 75.}    # metres from the eye where simple stones and tufts are enough
ABOVE = 1.          # metres of what stands on the relief of a block
LATER = 60.         # metres: the objects of a chunk come with the relief this much further
NOWHERE = (-9e5, -9e5)
COATS = "assets/animals.jpg"     # of the animals, see tools/animal_coats.py
NOISE = "assets/noise.png"
REFLECTED = .5     # size of what the pond reflects, against the picture
MIRROR = "mendlands_mirror"           # pass of what the pond reflects
SKY = "#B9C7CC"
# param[3]: cell under the pointer, then selected cell


def middle(terrain, key, side=CHUNK):
    """Middle of a chunk, or of a larger square, at the mean altitude of the map."""
    size = side * terrain.cell_m
    return (key[0] + .5) * size, (terrain.lowest + terrain.highest) / 2, (key[1] + .5) * size


class Renderer:
    """The chunks come rough at first, then as fine as their distance asks, then with their objects."""

    def __init__(self):
        self.meshes = {}        # handles by chunk, then by fineness; 0 is the rough one
        self.old = set()        # (chunk, fineness) made before a change of the relief
        self.parts = {}         # objects by chunk: a list of parts, see scatter()
        self.redo = {}          # number of first parts to place again, by chunk
        self.shown = {}         # number of parts drawn, by chunk
        self.changed = set()    # blocks whose objects are to be gathered again
        self.objects = {}       # transforms by block, then by kind and light
        self.copies = Copies()  # the same, on the graphics card
        self.sky = self.shader = None
        self.country = None     # mesh of the ground around the map
        self.making = None      # generator at work on it
        self.shapes = {}
        self.tops, self.measured = {}, None     # highest points of the squares, and the relief they are of
        self.level = None
        self.uploads = 0
        self.land = None        # the one which is drawn

    def note_changes(self, terrain):
        for key in terrain.dirty:
            self.old.update((key, fine) for fine in self.meshes.get(key, ()))
            if self.parts.get(key):
                self.redo[key] = len(self.parts[key])
        terrain.dirty.clear()

    @staticmethod
    def wanted(away, level):
        """Fineness and number of parts for a chunk: both go down with the distance, as what they draw gets too small to see."""
        return (min(level.fine, 1 + int(level.reach / max(away, 1))),
                math.ceil(level.parts * max(0, 1 - away / level.reach)))

    def waiting(self, terrain, level, eye):
        """Work left, the most useful first: rough relief everywhere, then what changed, then the rest from the eye outwards."""
        work = []
        for key in terrain.chunks():
            away = math.dist(middle(terrain, key), eye)
            made = self.meshes.get(key)
            if not made:
                work.append((-2e6 + away, key, "relief", 0))
                continue
            fine, parts = self.wanted(away, level)
            if fine not in made:
                work.append((away, key, "relief", fine))
            elif (key, fine) in self.old:
                work.append((-1e6 + away, key, "relief", fine))
            if self.redo.get(key):
                work.append((-1e6 + away + LATER, key, "objects", self.redo[key] - 1))
            elif len(self.parts.get(key, ())) < parts:
                work.append((away + LATER, key, "objects", len(self.parts.get(key, ()))))
            if self.shown.get(key, 0) != min(parts, len(self.parts.get(key, ()))):
                self.shown[key] = min(parts, len(self.parts.get(key, ())))
                self.changed.add((key[0] // BLOCK, key[1] // BLOCK))
        return sorted(work)

    def update_ground(self, ui, terrain, level, eye):
        """Do some of the work left, within the time given to a frame."""
        end = time.perf_counter() + WORK

        def out_of_time():
            return time.perf_counter() > end

        self.note_changes(terrain)
        for _, key, kind, amount in self.waiting(terrain, level, eye):
            if kind == "relief":
                if amount and not light_chunk(terrain, *key, out_of_time):
                    break
                self.send(ui, terrain, key, amount, level)
            else:
                found = scatter(terrain, *key, amount)
                parts = self.parts.setdefault(key, [])
                parts[amount:amount + 1] = [found]
                if self.redo.get(key):
                    self.redo[key] -= 1
                self.shown[key] = -1        # to be gathered again
            if out_of_time():
                break
        else:
            self.go_on_with_country(ui, terrain, out_of_time)
        while self.changed and not out_of_time():
            self.gather(ui, self.changed.pop())

    def top(self, terrain, key, side=BLOCK):
        """Highest point of a square of chunks."""
        if self.measured != terrain.version:
            self.measured = terrain.version
            self.tops.clear()
        if (key, side) not in self.tops:
            x, z, cells = key[0] * side * CHUNK, key[1] * side * CHUNK, side * CHUNK
            self.tops[key, side] = max(max(terrain.heights[j * terrain.side + x:j * terrain.side + x + cells + 1]) for j in range(z, z + cells + 1))
        return self.tops[key, side]

    def go_on_with_country(self, ui, terrain, out_of_time):
        """The country around never changes: it is made once, a few rows at a time."""
        if self.country is not None:
            return
        self.making = self.making or around(terrain)
        for made in self.making:
            if made:
                self.country, self.making = ui.mesh_upload(*made), None
                return
            if out_of_time():
                return

    def send(self, ui, terrain, key, fine, level):
        made = self.meshes.setdefault(key, {})
        vertices, indices = chunk(terrain, *key, fine) if fine else rough_chunk(terrain, *key)
        if fine in made:
            ui.mesh_update(made[fine], vertices, indices)
        else:
            made[fine] = ui.mesh_upload(vertices, indices)
        self.old.discard((key, fine))
        self.uploads += 1
        for other in [n for n in made if n != fine and (not n or n > level.fine)]:
            ui.mesh_release(made.pop(other))
            self.old.discard((key, other))

    def gather(self, ui, block):
        """Put together the objects of a block."""
        together = self.objects[block] = {}
        for x in range(block[0] * BLOCK, (block[0] + 1) * BLOCK):
            for z in range(block[1] * BLOCK, (block[1] + 1) * BLOCK):
                for found in self.parts.get((x, z), ())[:max(0, self.shown.get((x, z), 0))]:
                    for group, transforms in found.items():
                        together.setdefault(group, array("f")).extend(transforms)
        for group, transforms in together.items():
            self.copies.put(ui, (block, group), transforms)

    def draw(self, ui, terrain, camera, level, hovered, selected, height, things=(), brush=0, mirror=None, sun=None, resolution=1.):
        """Draw the map and the things of the game, see things.py. With a brush, its radius in metres, `hovered` is its centre
        in cells. `mirror` holds what the pond reflects, when it is seen, `sun` the hour, see sky.py, `resolution` the part of the pixels worked out along a side. Returns the point, the buttons and the thing under the pointer, or None."""
        if self.land != here.name:      # the country around is that of another land, and so are the colours of the ground
            if self.country is not None:
                ui.mesh_release(self.country)
            self.land, self.country, self.making, self.level, self.measured = here.name, None, None, None, None
        if level != self.level:
            self.level = level
            self.shader = SHADER.replace("// NATURE", nature(here.POND, WIDE + 9) + fire() + ANIMAL_SHADE).replace("// PEOPLE", BONES + SHADE + FRAMES).replace("// LAND", f"const float ASH = {here.ASH:.1f};\nconst vec3 GROWN = vec3{GROUND[here.CLIMATE]};") % (CELLS, TEXELS, *SUN, terrain.size_m, terrain.cell_m, level.octaves, str(level.close).lower(), str(level.shadow > 0).lower(),
                                    len(PAINTS), ", ".join("vec4(%.2f, %.2f, %.2f, %.1f)" % paint for paint in PAINTS.values()),
                                    "%.2f, %.2f, %.2f" % (here.FIRE[0], terrain.height(*here.FIRE) + 1.1, here.FIRE[1]), LEAN)
        if terrain.cast != bool(level.shadow):
            terrain.cast = bool(level.shadow)
            self.old.update((key, fine) for key, made in self.meshes.items() for fine in made)
        eye, sun = camera.eye, sun or slanted()
        self.update_ground(ui, terrain, level, eye)
        camera.look_around(terrain)
        if self.sky is None:
            self.sky = ui.mesh_upload(*dome())
            self.shapes = {STONE: (ui.mesh_upload(stone()), ui.mesh_upload(stone(True)), "#808080"),
                           TUFT: (ui.mesh_upload(tuft()), ui.mesh_upload(tuft(5, .07)), "#C0C0C0")}
        draws = self.compose(terrain, camera, level, (*(hovered or NOWHERE), *(selected or NOWHERE)), things, brush)
        if mirror is not None:
            # seen from under the water, the picture is the reflection upside down
            under = [(x, 2 * terrain.water - y, z) for x, y, z in (eye, camera.target)]
            ui.scene3d([*mirror, {"mesh": self.sky, "at": under[0], "scale": 1.2 * HORIZON, "color": "#FFFFFF"}], eye=under[0], target=under[1],
                       fov=camera.fov, near=camera.nearest, far=2 * HORIZON, width=REFLECTED, height=REFLECTED * height, background=SKY, shader=self.shader,
                       images=(NOISE, NOISE, COATS), repeat=True, vertex=WIND, name=MIRROR, shown=False, light=sun)
        hit = ui.scene3d(draws, eye=eye, target=camera.target, fov=camera.fov, near=camera.nearest,
                         far=2 * HORIZON, height=height, background=SKY, shader=self.shader, images=(NOISE, NOISE if mirror is None else "@" + MIRROR, COATS), repeat=True, hover=True,
                         samples=level.samples, vertex=WIND, light=sun,
                         shadow=(*camera.shaded(terrain), level.shadow) if level.shadow else None, resolution=resolution)
        if not hit:
            return None
        seen = things[hit[0]][1] if hit[0] < len(things) else None
        return hit[2:5], hit[5:7], seen and (seen[0], seen[1][hit[1]])

    def photograph(self, ui, terrain, camera, level, things, sun, name, wide, high):
        """The same scene in a small picture which is not shown, a pass of this name."""
        ui.scene3d(self.compose(terrain, camera, level, (*NOWHERE, *NOWHERE), things, 0), eye=camera.eye, target=camera.target, fov=camera.fov, near=camera.nearest,
                   far=2 * HORIZON, width=wide, height=high, background=SKY, shader=self.shader, images=(NOISE, NOISE, COATS), repeat=True, samples=4, vertex=WIND, light=sun, name=name, shown=False)

    @property
    def ready(self):
        """Whether all the relief has been drawn once."""
        return self.sky is not None and self.country is not None

    def compose(self, terrain, camera, level, marks, things, brush):
        """The elements of the picture: the things, the relief and its objects, the country and the sky."""
        sees, eye = camera.sight(), camera.eye
        size, tall = CHUNK * terrain.cell_m, (terrain.highest - terrain.lowest) / 2
        near = []
        for key, made in self.meshes.items():
            place = middle(terrain, key)
            if sees(*place, math.hypot(.71 * size, tall)) and not camera.hidden(terrain, place[0], self.top(terrain, key, 1), place[2], .71 * size):
                near.append((math.dist(place, eye), made))
        # the nearest first: what they hide is not worked out
        near.sort(key=lambda chunk: chunk[0])
        if terrain.cast:
            # true shadows take the place of the drawn ones; the marks cast none
            things = [(draw if not 1.5 < draw["params"][1] < 9 else {**draw, "shadow": False}, what) for draw, what in things if draw["params"] != SHADOW]
        draws = [{**draw, "params": marks} if draw["params"] == SHADOW else draw for draw, _ in things]
        water = round((terrain.water - 25) * 25.4) + 1 if terrain.water > 25 else 0
        relief = f"#00{round(10 * brush):02X}{water:02X}"
        for away, made in near:
            fine, _ = self.wanted(away, level)
            handle = made.get(fine) or made[max(made)]      # the best one until it comes
            draws.append({"mesh": handle, "color": relief, "params": marks, "shadow": False})
        size *= BLOCK
        for block, together in self.objects.items():
            place = middle(terrain, block, CHUNK * BLOCK)
            if not sees(*place, math.hypot(.71 * size, tall)) or camera.hidden(terrain, place[0], self.top(terrain, block) + ABOVE, place[2], .71 * size):
                continue
            nearest = math.dist(place, eye) - .71 * size
            for kind, light in together:
                fine, simple, color = self.shapes[kind]
                draws.append({"mesh": simple if nearest > PLAIN[kind] else fine, "transforms": self.copies.kept[block, (kind, light)][0], "color": color,
                              "params": ((light + .5) / LIGHTS, 0, 0, 0), "pick": False, "shadow": False})
        if self.country is not None:
            draws.append({"mesh": self.country, "color": "#000000", "params": (*NOWHERE, *NOWHERE), "pick": False, "shadow": False})
        draws.append({"mesh": self.sky, "at": eye, "scale": 1.2 * HORIZON, "color": "#FFFFFF", "pick": False, "shadow": False})
        return draws
