"""Drawing of the map: relief by chunks, marks of the cells, and what is under the pointer."""
from array import array
import math
import time

from .camera import FOV
from .details import LIGHTS, STONE, TUFT, scatter, stone, tuft
from .light import light_chunk
from .meshes import HORIZON, around, chunk, dome, rough_chunk
from .terrain import CHUNK, SUN

WORK = .005         # seconds given to the relief in a frame; a piece of work is never cut
BLOCK = 4           # chunks along the side of a block, whose objects are drawn together
LATER = 60.         # metres: the objects of a chunk come with the relief this much further
NOWHERE = (-9e5, -9e5)
SKY = "#B9C7CC"
# param[3]: cell under the pointer, then selected cell
# param[1].x: 0 relief, 0.5 stones, 0.75 tufts, 1 sky
# param[3] of the stones and tufts: x light of the sun
SHADER = """
const vec3 SUN = vec3(%f, %f, %f);
const float SIZE = %f, CELL = %f;
const int OCTAVES = %d;
const bool CLOSE = %s;
const vec3 SKY = vec3(0.725, 0.780, 0.800);
float hash(vec2 p)
{
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
// Smooth noise with gradients on a grid, mostly between 0.2 and 0.8
float knot(vec2 i, vec2 f, vec2 o)
{
    float a = 6.2832 * hash(i + o);
    return dot(vec2(cos(a), sin(a)), f - o);
}
float value(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    vec2 t = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return 0.5 + 0.75 * mix(mix(knot(i, f, vec2(0, 0)), knot(i, f, vec2(1, 0)), t.x),
                            mix(knot(i, f, vec2(0, 1)), knot(i, f, vec2(1, 1)), t.x), t.y);
}
// Layers of noise; those finer than a pixel fade out, so that nothing sparkles from afar
float layers(vec2 p, float size)
{
    float sum = 0.0, strength = 0.5, whole = 0.5 - exp2(float(-OCTAVES - 1));
    for (int k = 0; k < OCTAVES; k++)
    {
        if (size > 0.6)
            return clamp(0.5 + 1.35 * (sum + strength * (1.0 - exp2(float(k - OCTAVES))) - whole), 0.0, 1.0);
        sum += strength * mix(value(p), 0.5, smoothstep(0.2, 0.6, size));
        p = mat2(1.6, 1.2, -1.2, 1.6) * p + 17.3;
        size *= 2.0;
        strength *= 0.5;
    }
    return clamp(0.5 + 1.35 * (sum - whole), 0.0, 1.0);
}
float outline(vec2 place, vec2 cell, float width, float pixel)
{
    vec2 d = abs(place - cell - 0.5);
    float edge = max(d.x, d.y);
    return smoothstep(0.5 - width - pixel, 0.5 - width, edge) * (1.0 - smoothstep(0.5, 0.5 + pixel, edge));
}
// Scattered pebbles: x height, y shade of the pebble
vec2 pebbles(vec2 p, float size)
{
    vec2 i = floor(p), best = vec2(0.0, 0.5);
    for (int y = -1; y <= 1; y++)
        for (int x = -1; x <= 1; x++)
        {
            vec2 c = i + vec2(x, y);
            float h = hash(c + 3.7);
            vec2 d = c + vec2(hash(c), hash(c + 19.1)) - p;
            d = mat2(0.8, 0.6, -0.6, 0.8) * d * vec2(1.0, 0.75 + 0.6 * h);
            float round_ = 1.0 - dot(d, d) / (0.02 + 0.14 * h * h * h);
            if (round_ > best.x)
                best = vec2(round_, hash(c + 7.7));
        }
    best.x = sqrt(best.x) * (1.0 - smoothstep(0.15, 0.45, size));
    return best;
}
vec3 lit(vec3 color, vec3 n, float sun, float sky)
{
    vec3 light = vec3(1.36, 1.24, 1.05) * max(dot(n, SUN), 0.0) * sun
               + vec3(0.34, 0.39, 0.46) * sky * sky * (0.62 + 0.38 * n.y) + vec3(0.11, 0.095, 0.075) * (1.0 - sky);
    return color * color * light * 1.5;
}
vec4 screen(vec3 color)
{
    // soft shoulder for the highlights, then back to the screen
    color = color * (1.0 + color * 0.12) / (1.0 + color * 0.55);
    return vec4(sqrt(clamp(color * 1.25, 0.0, 1.0)), 1.0);
}
vec4 hazy(vec4 color, float deep)
{
    return vec4(mix(color.rgb, SKY, 0.97 * (1.0 - exp(-max(deep - 120.0, 0.0) / 1500.0))), 1.0);
}
vec4 shade(vec3 position, vec3 normal, vec2 uv)
{
    vec3 n = normalize(normal);
    // distance ahead of the eye, from the matrix of the camera
    float deep = dot(vec4(param[4].w, param[5].w, param[6].w, param[7].w), vec4(position, 1.0));
    vec2 place = position.xz;
    float kind = param[1].x;
    if (kind > 0.9)
    {
        // the sky, seen from the middle of its dome: haze at the horizon, thin clouds
        vec3 way = normalize(position);
        float up = max(way.y, 0.0);
        vec3 blue = mix(SKY, vec3(0.36, 0.55, 0.75), 1.0 - exp(-5.0 * up));
        vec2 cloud = way.xz / (up + 0.12) * 1.6;
        float cover = smoothstep(0.48, 0.80, layers(cloud * vec2(1.0, 1.7) + 3.0, length(fwidth(cloud))));
        blue = mix(blue, vec3(0.90, 0.92, 0.93), 0.75 * cover * smoothstep(0.02, 0.22, up));
        return vec4(blue + 0.10 * pow(max(dot(way, SUN), 0.0), 12.0), 1.0);
    }
    float broad = layers(place * 0.07 + 5.0, 0.05);
    if (kind > 0.6)
    {
        vec3 blade = mix(vec3(0.62, 0.57, 0.41), vec3(0.42, 0.45, 0.28), smoothstep(0.35, 0.65, broad + 0.3 * (uv.x - 0.5)));
        return hazy(screen(lit(blade * (0.55 + 0.55 * uv.y), n, param[3].x, 0.55 + 0.45 * uv.y)), deep);
    }
    if (kind > 0.3)
    {
        float grain = value(position.xz * 4.0 + position.y * 3.0);
        return hazy(screen(lit(mix(vec3(0.54, 0.51, 0.46), vec3(0.74, 0.71, 0.65), grain), n, param[3].x, 0.75 + 0.25 * n.y)), deep);
    }

    float pixel = max(length(fwidth(position)), 1e-4);
    float fine = layers(place * 0.9, pixel * 0.9);
    float grit = layers(place * 5.0, pixel * 5.0);
    vec2 stones = CLOSE && pixel < 0.14 ? pebbles(place * 3.2, pixel * 3.2) : vec2(0.0, 0.5);
    // the walls are seen from two sides, blended where they turn
    float side = smoothstep(0.35, 0.65, abs(n.x) / (abs(n.x) + abs(n.z) + 1e-4));
    float rough = 0.5, clefts = 0.5;
    if (n.y < 0.99)
    {
        rough = mix(layers(position.xy * vec2(0.55, 1.5), pixel * 1.5), layers(position.zy * vec2(0.55, 1.5) + 9.0, pixel * 1.5), side);
        clefts = mix(layers(position.xy * vec2(1.5, 0.35) + 40.0, pixel * 1.5), layers(position.zy * vec2(1.5, 0.35) + 60.0, pixel * 1.5), side);
    }
    float steep = 1.0 - smoothstep(0.66, 0.86, n.y + 0.30 * (fine - 0.5));

    // limestone: uneven beds, broken joints, upright clefts, rusty runs
    float bed = position.y * 0.85 + 1.1 * broad + 0.8 * (rough - 0.5);
    float tone = mix(hash(vec2(floor(bed), 5.0)), hash(vec2(floor(bed) + 1.0, 5.0)), smoothstep(0.85, 1.0, fract(bed)));
    float joint = (1.0 - smoothstep(0.0, 0.075, abs(fract(bed + 0.075) - 0.075))) * smoothstep(0.38, 0.62, clefts);
    float cleft = (1.0 - smoothstep(0.0, 0.09, abs(clefts - 0.42))) * smoothstep(0.40, 0.60, rough);
    vec3 rock = mix(vec3(0.50, 0.48, 0.44), vec3(0.77, 0.75, 0.70), 0.40 * tone + 0.60 * rough);
    rock *= 1.0 - (0.26 * joint + 0.12 * cleft) * (1.0 - smoothstep(0.15, 0.5, pixel));
    // layers of ground from the rim down: red earth, ochre and white rock, then grey-blue rock
    float layer = position.y + 7.0 * (broad - 0.5) + 2.5 * (rough - 0.5) + 0.02 * (place.x - 0.6 * place.y);
    vec3 strata = mix(vec3(0.74, 0.78, 0.84), mix(vec3(1.08, 0.98, 0.84), vec3(1.08, 1.05, 1.0), smoothstep(0.35, 0.65, clefts)), smoothstep(8.0, 15.0, layer));
    strata = mix(strata, vec3(1.02, 0.78, 0.64), smoothstep(25.0, 29.0, layer));
    rock *= strata;
    rock = mix(rock, vec3(0.56, 0.44, 0.33), 0.40 * smoothstep(0.55, 0.75, clefts) * smoothstep(0.40, 0.65, broad));

    // pale dust and pebbles on the benches, damp clay at the bottom, dry grass above
    float mottled = 0.6 * fine + 0.4 * broad;
    vec3 dust = mix(vec3(0.54, 0.50, 0.44), vec3(0.72, 0.68, 0.61), smoothstep(0.25, 0.75, 0.75 * mottled + 0.25 * grit));
    vec3 clay = mix(vec3(0.30, 0.27, 0.23), vec3(0.44, 0.39, 0.33), 0.6 * fine + 0.4 * grit);
    vec3 straw = mix(vec3(0.55, 0.50, 0.37), vec3(0.70, 0.64, 0.49), grit);
    vec3 green = mix(vec3(0.33, 0.36, 0.24), vec3(0.46, 0.47, 0.33), grit);
    vec3 grass = mix(green, straw, smoothstep(0.25, 0.75, mottled));
    grass = mix(grass, dust * 0.94, 0.75 * smoothstep(0.60, 0.72, mottled));
    dust *= mix(vec3(1.0), strata, 0.55);
    vec3 ground = mix(clay, dust, smoothstep(0.4, 3.2, position.y + 1.8 * (fine - 0.5)));
    float top = 1.0 - smoothstep(0.25, 0.75, length(normal) - 1.0 + 0.5 * (fine - 0.5));
    // woods on the hills around, only as a colour
    float beyond = length(max(max(-place, place - SIZE), 0.0));
    if (beyond > 30.0)
    {
        float woods = smoothstep(30.0, 260.0, beyond) * smoothstep(0.44, 0.58, layers(place * 0.006 + 2.0, pixel * 0.006) + 0.35 * (layers(place * 0.05, pixel * 0.05) - 0.5));
        grass = mix(grass, vec3(0.25, 0.31, 0.21) * (0.8 + 0.4 * fine), woods);
    }
    stones.x *= smoothstep(0.35, 0.60, fine) * (1.0 - 0.75 * top) * (1.0 - steep);
    ground = mix(ground, grass, top);
    ground = mix(ground, mix(vec3(0.50, 0.47, 0.43), vec3(0.78, 0.76, 0.71), stones.y), smoothstep(0.0, 0.35, stones.x));
    vec3 color = mix(ground, rock, steep);

    // small bumps, from the slope of the noise between neighbouring pixels
    if (CLOSE)
    {
        float bump = mix(0.045 * grit + 0.05 * stones.x, 0.42 * rough + 0.20 * clefts - 0.06 * joint - 0.03 * cleft, steep);
        vec3 dx = dFdx(position), dy = dFdy(position);
        vec3 r1 = cross(dy, n), r2 = cross(n, dx);
        float det = dot(dx, r1);
        vec3 slope = sign(det) * (dFdx(bump) * r1 + dFdy(bump) * r2);
        n = normalize(max(abs(det), 1e-9) * n - slope * (1.0 - smoothstep(0.08, 0.35, pixel)));
    }
    color = lit(color, n, uv.x, uv.y);

    vec2 at = place / CELL;
    float hair = length(fwidth(at));
    vec2 chosen = abs(at - param[3].zw - 0.5);
    color = mix(color, vec3(0.95, 0.56, 0.14), 0.38 * step(max(chosen.x, chosen.y), 0.5));
    color = mix(color, vec3(1.00, 0.66, 0.20), outline(at, param[3].zw, max(0.06, 1.2 * hair), hair));
    color = mix(color, vec3(0.95, 0.97, 0.90), 0.85 * outline(at, param[3].xy, max(0.035, hair), hair));
    return hazy(screen(color), deep);
}
"""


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
        self.sky = self.shader = None
        self.country = None     # mesh of the ground around the map
        self.making = None      # generator at work on it
        self.shapes = {}
        self.level = None
        self.uploads = 0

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
            self.gather(self.changed.pop())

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

    def gather(self, block):
        """Put together the objects of a block."""
        together = self.objects[block] = {}
        for x in range(block[0] * BLOCK, (block[0] + 1) * BLOCK):
            for z in range(block[1] * BLOCK, (block[1] + 1) * BLOCK):
                for found in self.parts.get((x, z), ())[:max(0, self.shown.get((x, z), 0))]:
                    for group, transforms in found.items():
                        together.setdefault(group, array("f")).extend(transforms)

    def draw(self, ui, terrain, camera, level, hovered, selected, height):
        """Draw the map. Returns the point and the buttons under the pointer, or None."""
        if level != self.level:
            self.level = level
            self.shader = SHADER % (*SUN, terrain.size_m, terrain.cell_m, level.octaves, str(level.close).lower())
        eye = camera.eye
        self.update_ground(ui, terrain, level, eye)
        if self.sky is None:
            self.sky = ui.mesh_upload(*dome())
            self.shapes = {STONE: (ui.mesh_upload(stone()), "#808080"), TUFT: (ui.mesh_upload(tuft()), "#C0C0C0")}
        marks = (*(hovered or NOWHERE), *(selected or NOWHERE))
        sees = camera.sight()
        size, tall = CHUNK * terrain.cell_m, (terrain.highest - terrain.lowest) / 2
        near = []
        for key, made in self.meshes.items():
            place = middle(terrain, key)
            if sees(*place, math.hypot(.71 * size, tall)):
                near.append((math.dist(place, eye), made))
        # the nearest first: what they hide is not worked out
        near.sort(key=lambda chunk: chunk[0])
        draws = []
        for away, made in near:
            fine, _ = self.wanted(away, level)
            handle = made.get(fine) or made[max(made)]      # the best one until it comes
            draws.append({"mesh": handle, "color": "#000000", "params": marks})
        size *= BLOCK
        for block, together in self.objects.items():
            if not sees(*middle(terrain, block, CHUNK * BLOCK), math.hypot(.71 * size, tall)):
                continue
            for (kind, light), transforms in together.items():
                mesh, color = self.shapes[kind]
                draws.append({"mesh": mesh, "transforms": transforms, "color": color,
                              "params": ((light + .5) / LIGHTS, 0, 0, 0), "pick": False})
        if self.country is not None:
            draws.append({"mesh": self.country, "color": "#000000", "params": (*NOWHERE, *NOWHERE), "pick": False})
        draws.append({"mesh": self.sky, "at": eye, "scale": 1.2 * HORIZON, "color": "#FFFFFF", "pick": False})
        return ui.scene3d(draws, eye=eye, target=camera.target, fov=FOV, near=camera.nearest,
                          far=2 * HORIZON, height=height, background=SKY, shader=self.shader, hover=True,
                          samples=level.samples)
