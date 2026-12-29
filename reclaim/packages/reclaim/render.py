"""Drawing of the map: relief by chunks, marks of the cells, and what is under the pointer."""
from array import array
import math
import time

from .details import LIGHTS, STONE, TUFT, scatter, stone, tuft
from .meshes import chunk, table
from .terrain import CHUNK, SUN

WORK = .005         # seconds given to the relief in a frame; a piece of work is never cut
FOV = 36
NOWHERE = (-9, -9)
SKY = "#B9C7CC"
# param[3]: cell under the pointer, then selected cell
# param[1].x: 0 relief, 0.5 stones, 0.75 tufts, 1 table below the map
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
vec4 shade(vec3 position, vec3 normal, vec2 uv)
{
    vec3 n = normalize(normal);
    vec2 place = position.xz;
    float kind = param[1].x;
    if (kind > 0.9)
    {
        // the table: the background colour, with the soft shadow of the map
        vec2 beyond = max(abs(place - SIZE * 0.5 - vec2(5.0, -3.0)) - SIZE * 0.5, 0.0);
        return vec4(SKY * (1.0 - 0.42 * exp(-length(beyond) / 9.0)), 1.0);
    }
    float broad = layers(place * 0.07 + 5.0, 0.05);
    if (kind > 0.6)
    {
        vec3 blade = mix(vec3(0.62, 0.57, 0.41), vec3(0.42, 0.45, 0.28), smoothstep(0.35, 0.65, broad + 0.3 * (uv.x - 0.5)));
        return screen(lit(blade * (0.55 + 0.55 * uv.y), n, param[3].x, 0.55 + 0.45 * uv.y));
    }
    if (kind > 0.3)
    {
        float grain = value(position.xz * 4.0 + position.y * 3.0);
        return screen(lit(mix(vec3(0.54, 0.51, 0.46), vec3(0.74, 0.71, 0.65), grain), n, param[3].x, 0.75 + 0.25 * n.y));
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
    rock = mix(rock, vec3(0.56, 0.44, 0.33), 0.40 * smoothstep(0.55, 0.75, clefts) * smoothstep(0.40, 0.65, broad));

    // pale dust and pebbles on the benches, damp clay at the bottom, dry grass above
    float mottled = 0.6 * fine + 0.4 * broad;
    vec3 dust = mix(vec3(0.54, 0.50, 0.44), vec3(0.72, 0.68, 0.61), smoothstep(0.25, 0.75, 0.75 * mottled + 0.25 * grit));
    vec3 clay = mix(vec3(0.30, 0.27, 0.23), vec3(0.44, 0.39, 0.33), 0.6 * fine + 0.4 * grit);
    vec3 straw = mix(vec3(0.55, 0.50, 0.37), vec3(0.70, 0.64, 0.49), grit);
    vec3 green = mix(vec3(0.33, 0.36, 0.24), vec3(0.46, 0.47, 0.33), grit);
    vec3 grass = mix(green, straw, smoothstep(0.25, 0.75, mottled));
    grass = mix(grass, dust * 0.94, 0.75 * smoothstep(0.60, 0.72, mottled));
    vec3 ground = mix(clay, dust, smoothstep(0.4, 3.2, position.y + 1.8 * (fine - 0.5)));
    float top = smoothstep(13.6, 15.8, position.y + 4.0 * (fine - 0.5) + 2.0 * (broad - 0.5));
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
    return screen(color);
}
"""


class Renderer:
    def __init__(self):
        self.ground = {}        # handles, by chunk
        self.fine = {}          # squares by cell of these meshes
        self.scattered = {}     # tries and transforms, by chunk
        self.objects = {}       # transforms of the whole map, by kind and light
        self.table = self.shader = None
        self.shapes = {}
        self.level = None
        self.uploads = 0

    def waiting(self, terrain, level, x, z):
        """Work left, the most useful first: a coarse relief everywhere, then the fine one and its objects,
        from the point looked at outwards."""
        work = []
        size = CHUNK * terrain.cell_m
        for key in terrain.chunks():
            away = math.hypot((key[0] + .5) * size - x, (key[1] + .5) * size - z)
            if key not in self.ground:
                work.append((0, away, key, "relief", 1))
                continue
            # A chunk already fine stays so a little further, not to change at every step.
            near = away < level.reach * (1.2 if self.scattered.get(key, (0,))[0] else 1)
            fine, tries = (level.fine, level.tries) if near else (1, 0)
            if key in terrain.dirty or self.fine[key] != fine:
                work.append((1, away, key, "relief", fine))
            elif self.scattered.get(key, (0,))[0] != tries:
                work.append((2, away, key, "objects", tries))
        return sorted(work)

    def update_ground(self, ui, terrain, level, x, z):
        """Do some of the work left, within the time given to a frame."""
        start = time.perf_counter()
        changed = False
        for _, _, key, kind, amount in self.waiting(terrain, level, x, z):
            if kind == "relief":
                vertices, indices = chunk(terrain, *key, amount)
                if key in self.ground:
                    ui.mesh_update(self.ground[key], vertices, indices)
                else:
                    self.ground[key] = ui.mesh_upload(vertices, indices)
                if key in terrain.dirty and key in self.scattered:
                    self.scattered[key] = -1, self.scattered[key][1]    # placed again on the new relief
                self.fine[key] = amount
                terrain.dirty.discard(key)
                self.uploads += 1
            else:
                self.scattered[key] = amount, scatter(terrain, *key, amount)
                changed = True
            if time.perf_counter() - start > WORK:
                break
        if changed:
            self.objects = {}
            for _, found in self.scattered.values():
                for group, transforms in found.items():
                    self.objects.setdefault(group, array("f")).extend(transforms)

    def draw(self, ui, terrain, camera, level, hovered, selected, height):
        """Draw the map. Returns the point and the buttons under the pointer, or None."""
        if level != self.level:
            self.level = level
            self.shader = SHADER % (*SUN, terrain.size_m, terrain.cell_m, level.octaves, str(level.close).lower())
        self.update_ground(ui, terrain, level, camera.x, camera.z)
        if self.table is None:
            self.table = ui.mesh_upload(*table(terrain.size_m))
            self.shapes = {STONE: (ui.mesh_upload(stone()), "#808080"), TUFT: (ui.mesh_upload(tuft()), "#C0C0C0")}
        marks = (*(hovered or NOWHERE), *(selected or NOWHERE))
        draws = [{"mesh": handle, "color": "#000000", "params": marks}
                 for handle in self.ground.values()]
        draws.append({"mesh": self.table, "color": "#FFFFFF", "pick": False})
        for (kind, light), transforms in self.objects.items():
            mesh, color = self.shapes[kind]
            if transforms:
                draws.append({"mesh": mesh, "transforms": transforms, "color": color,
                              "params": ((light + .5) / LIGHTS, 0, 0, 0), "pick": False})
        return ui.scene3d(draws, eye=camera.eye, target=camera.target, fov=FOV, near=1, far=900,
                          height=height, background=SKY, shader=self.shader, hover=True,
                          samples=self.level.samples)
