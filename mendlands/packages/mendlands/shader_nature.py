"""Shader of the plants and of the water, put into the one of the scene, see shader.py."""

NATURE = """
// Matter of the plants, in the order of models_nature.py: dark, then light colour
const vec3 DARK[27] = vec3[27](vec3(0.22, 0.29, 0.13), vec3(0.30, 0.36, 0.17), vec3(0.14, 0.22, 0.13), vec3(0.22, 0.32, 0.13), vec3(0.27, 0.37, 0.15),
    vec3(0.34, 0.42, 0.19), vec3(0.43, 0.30, 0.58), vec3(0.86, 0.86, 0.82), vec3(0.88, 0.68, 0.12), vec3(0.70, 0.36, 0.50),
    vec3(0.28, 0.24, 0.20), vec3(0.74, 0.72, 0.67), vec3(0.46, 0.31, 0.22), vec3(0.22, 0.36, 0.17), vec3(0.22, 0.16, 0.12),
    vec3(0.42, 0.41, 0.39), vec3(0.58, 0.50, 0.32),
    vec3(0.33, 0.38, 0.27), vec3(0.11, 0.18, 0.11), vec3(0.34, 0.41, 0.17), vec3(0.31, 0.35, 0.14), vec3(0.34, 0.43, 0.19), vec3(0.50, 0.46, 0.38), vec3(0.50, 0.44, 0.20), vec3(0.74, 0.10, 0.06), vec3(0.86, 0.42, 0.10), vec3(0.14, 0.24, 0.66));
const vec3 LIGHT[27] = vec3[27](vec3(0.43, 0.48, 0.24), vec3(0.50, 0.54, 0.30), vec3(0.32, 0.39, 0.25), vec3(0.42, 0.49, 0.26), vec3(0.56, 0.59, 0.32),
    vec3(0.58, 0.62, 0.33), vec3(0.68, 0.54, 0.82), vec3(1.00, 1.00, 0.97), vec3(1.00, 0.86, 0.25), vec3(0.88, 0.58, 0.70),
    vec3(0.46, 0.41, 0.34), vec3(0.95, 0.93, 0.89), vec3(0.70, 0.49, 0.34), vec3(0.44, 0.55, 0.27), vec3(0.35, 0.26, 0.19),
    vec3(0.70, 0.68, 0.64), vec3(0.80, 0.73, 0.52),
    vec3(0.60, 0.65, 0.53), vec3(0.25, 0.34, 0.20), vec3(0.60, 0.65, 0.33), vec3(0.54, 0.56, 0.27), vec3(0.58, 0.65, 0.33), vec3(0.74, 0.70, 0.60), vec3(0.78, 0.70, 0.40), vec3(0.95, 0.26, 0.14), vec3(0.98, 0.68, 0.22), vec3(0.36, 0.50, 0.92));

// The noise as it is in the picture
float kept(vec2 p, float size)
{
    return textureLod(image0, p / CELLS, max(0.0, log2(size * TEXELS))).r;
}
vec3 heaven(vec3 way, float size)
{
    float up = max(way.y, 0.0);
    vec3 blue = mix(SKY, mix(vec3(0.42, 0.61, 0.82), vec3(0.20, 0.40, 0.68), smoothstep(0.10, 0.75, up)), 1.0 - exp(-7.0 * up));
    // heaps of cloud, white towards the sun and grey under
    vec2 cloud = way.xz / (up + 0.12) * 0.75 + 3.0;
    float thick = layers(cloud, size) + 0.20 * (layers(cloud * 3.7, size * 3.7) - 0.5) + 0.25 * (kept(cloud * 0.23 + 9.0, size) - 0.5);
    float cover = smoothstep(0.54, 0.70, thick);
    float lit_ = clamp(0.62 + 2.6 * (thick - kept(cloud + 0.16 * normalize(SUN.xz), max(size, 0.03))) - 0.9 * smoothstep(0.62, 0.95, thick), 0.0, 1.0);
    vec3 heap = mix(vec3(0.66, 0.71, 0.78), vec3(1.0, 0.985, 0.95), lit_);
    if (dark + red + grey + sand > 0.0)
    {
        // evening: rose low and violet above, the clouds lit from under; then the stars
        blue = mix(blue, mix(SKY, mix(vec3(0.80, 0.52, 0.48), vec3(0.32, 0.36, 0.56), smoothstep(0.05, 0.45, up)), 1.0 - exp(-7.0 * up)), red);
        heap = mix(heap, mix(vec3(0.55, 0.42, 0.50), vec3(1.0, 0.70, 0.46), lit_), red);
        vec2 dots = way.xz / (up + 0.35) * 46.0, spot = floor(dots), near = fract(dots) - 0.5 - 0.6 * (vec2(hash(spot), hash(spot + 9.1)) - 0.5);
        float star = step(0.90, hash(spot + 4.3)) * smoothstep(0.012, 0.0, dot(near, near)) * (0.4 + 0.6 * hash(spot + 2.2)) * smoothstep(0.04, 0.25, up);
        blue = mix(blue, mix(SKY, vec3(0.018, 0.032, 0.080), 1.0 - exp(-5.0 * up)) + 0.85 * star, dark);
        heap = mix(heap, mix(vec3(0.055, 0.070, 0.110), vec3(0.150, 0.180, 0.250), lit_), dark);
        cover = mix(cover, 1.0, 0.85 * grey) * (1.0 - 0.5 * sand);
        heap = mix(heap, mix(vec3(0.40, 0.44, 0.49), vec3(0.66, 0.69, 0.73), lit_) * (1.0 - 0.85 * dark), 0.9 * grey);
        blue = mix(blue, SKY * (1.0 - 0.15 * up), 0.92 * sand);
        heap = mix(heap, SKY, sand);
    }
    return mix(blue, heap, 0.94 * cover * smoothstep(0.03, 0.20, up));
}
// Place of the eye, from the matrix of the camera
vec3 seeing()
{
    vec3 a = vec3(param[4].x, param[5].x, param[6].x), b = vec3(param[4].y, param[5].y, param[6].y), c = vec3(param[4].w, param[5].w, param[6].w);
    return -(param[7].x * cross(b, c) + param[7].y * cross(c, a) + param[7].w * cross(a, b)) / dot(a, cross(b, c));
}
vec4 plant(vec3 position, vec3 n, vec2 uv, float deep)
{
    int matter = clamp(int(uv.x), 0, 26);
    bool tree = matter < 4 || matter > 16 && matter < 22, leafed = tree || matter < 6 || matter == 23, petal = matter > 5 && matter < 10 || matter > 23;
    float vary = fract(uv.x), open_ = tree ? floor(uv.y) / 14.0 : uv.y, sun = param[3].x * (tree ? fract(uv.y) : uv.y * uv.y), pixel = length(fwidth(position));
    // the shade inside a tree is already known: its neighbours only dim it
    sun *= tree ? 0.30 + 0.70 * cast_() : cast_();
    float broad = kept(position.xz * 0.11 + 3.0, 0.1);
    vec3 color = mix(DARK[matter], LIGHT[matter], clamp(vary + 0.7 * (broad - 0.5), 0.0, 1.0));
    float through = 0.0;
    if (leafed)
    {
        color = mix(color, color * vec3(1.12, 1.00, 0.80), smoothstep(0.45, 0.80, kept(position.xz * 0.06 + 11.0, 0.1)));
        through = tree ? 0.40 : 0.36;
    }
    else if (petal)
        through = 0.35;
    else if (matter == 10 || matter == 12 || matter == 22)      // bark, split along the trunk
        color *= 0.55 + 0.9 * layers(vec2(vary * 14.0, position.y * 1.6), max(pixel * 5.0, 0.02));
    else if (matter == 11)                      // the birch: dark dashes around the trunk
    {
        float dash = smoothstep(0.60, 0.68, layers(vec2(vary * 5.0, position.y * 9.0), max(pixel * 9.0, 0.02)));
        color = mix(color, vec3(0.20, 0.18, 0.16), dash * 0.85);
    }
    else if (matter == 15)                      // boulder, moss on its top
    {
        float grain = layers(position.xz * 1.3 + position.y * vec2(1.9, 1.1), max(pixel * 1.9, 0.01)), spots = layers(position.zy * 5.0 + position.x * 2.0, max(pixel * 5.0, 0.01));
        color = mix(DARK[15], LIGHT[15], 0.65 * grain + 0.35 * spots);
        color = mix(color, mix(vec3(0.27, 0.34, 0.15), vec3(0.45, 0.50, 0.24), spots), smoothstep(0.55, 0.85, n.y + 0.9 * (grain - 0.5)) * 0.85 * param[3].y);
        n = bumped(position, n, 0.05 * grain + 0.012 * spots, 1.0 - smoothstep(0.02, 0.15, pixel));
    }
    vec3 way = normalize(position - seeing());
    float facing = leafed || petal || matter == 16 ? max(0.70 * dot(n, SUN) + 0.30, 0.0) : max(dot(n, SUN), 0.0), against = max(dot(way, SUN), 0.0);
    vec3 light = SUNLIGHT * facing * sun + SKYLIGHT * mix(0.10, 1.0, open_) * (0.70 + 0.30 * n.y);
    vec3 leaf = color * color, day = SUNLIGHT / vec3(1.56, 1.34, 1.02);
    vec3 shown = leaf * (light + glow) * 1.5;
    // the sun through the leaves, stronger when it is ahead, and what they throw back to each other
    shown += leaf * day * vec3(1.35, 1.30, 0.50) * through * sun * (0.22 + 1.6 * against * against * against);
    shown += leaf * leaf * day * vec3(0.9, 1.0, 0.5) * through * open_;
    // the sky on the waxed face of a leaf
    if (leafed)
        shown += (day * vec3(1.0, 0.95, 0.84) * 0.30 * sun * pow(max(dot(n, normalize(SUN - way)), 0.0), 14.0) + SKYLIGHT * 0.05 * open_) * (0.4 + 0.6 * vary);
    return hazy(screen(shown), deep);
}
const float RIPPLE = 0.036;
float swell(vec2 p, float time, float size)
{
    return 0.60 * kept(p * 0.55 + vec2(0.16, 0.10) * time, size * 0.55) + 0.28 * kept(p.yx * 1.7 - vec2(0.21, -0.13) * time, size * 1.7)
         + 0.12 * kept(p * 4.6 + vec2(-0.33, 0.27) * time, size * 4.6);
}
// Running water, see lake_view.py: uv holds its side, from 10 to 12, and the seconds it has run, so that it draws out where it is fast
vec4 stream(vec3 position, float full, float rough, vec2 uv, float deep)
{
    float side = uv.x - 11.0, time = param[3].w, size = max(length(fwidth(position)), 1e-3);
    vec2 run = vec2(side * 1.3, 1.4 * (uv.y - time));
    float threads = kept(run * vec2(2.2, 0.8), size), drops = kept(run * vec2(5.0, 2.4) + 7.0, 2.4 * size);
    float foam = smoothstep(0.50 - 0.08 * rough, 0.72 - 0.04 * rough, 0.6 * threads + 0.4 * drops);
    float edge = 1.0 - smoothstep(0.55, 1.0, abs(side) + 0.7 * (threads - 0.5));
    vec3 color = mix(vec3(0.10, 0.20, 0.22), vec3(0.95, 0.98, 1.0), 0.25 + 0.75 * foam) * (0.55 + 0.45 * cast_()) * sqrt(SUNLIGHT / vec3(1.56, 1.34, 1.02) * 0.8 + 0.1 * SKYLIGHT);
    return vec4(hazy(screen(color * color * 1.5), deep).rgb, clamp(full * edge * mix(0.08 + 0.55 * foam, 0.45 + 0.55 * foam, rough), 0.0, 1.0));
}
// The swell carried by a current, in m/s: two pictures of it drift in turn, each one starting again while the other is seen
float ripples(vec2 p, float size)
{
    return 0.62 * kept(p, size) + 0.38 * kept(p.yx * 2.9, size * 2.9);
}
float carried(vec2 p, vec2 current, float time, float size)
{
    float one = fract(time / 2.4), two = fract(time / 2.4 + 0.5), share = abs(2.0 * one - 1.0);
    return mix(ripples(1.5 * (p - 2.4 * one * current), 1.5 * size), ripples(1.5 * (p - 2.4 * two * current) + 17.0, 1.5 * size), share);
}
// Still water, or the one of an open stream, whose normal leans by its current: its bottom through a depth of uv.x metres, the sky and the trees of its banks on it.
// param[1].y: 1 when image1 holds its mirror; param[1].z: 1 without the reeds of the pond, else how muddy it is, up to 0.447; param[3]: place of the eye, then the time
vec4 water(vec3 position, vec3 normal, vec2 uv, float deep)
{
    if (uv.x > 9.0)
        return stream(position, normal.y, normal.x, uv, deep);
    float mud = param[1].z < 0.5 ? param[1].z / 0.447 : 0.0;
    vec3 way = normalize(position - param[3].xyz);
    vec2 place = position.xz;
    float time = param[3].w, size = max(length(fwidth(place)), 1e-4), depth = max(uv.x, 0.0), sun = uv.y * cast_();
    float step_ = max(0.10, 1.5 * size), pace = length(normal.xz);
    bool runs = pace > 0.02;
    float here = runs ? carried(place, normal.xz, time, size) : swell(place, time, size);
    vec2 climb = (runs ? vec2(carried(place + vec2(step_, 0.0), normal.xz, time, size), carried(place + vec2(0.0, step_), normal.xz, time, size))
                       : vec2(swell(place + vec2(step_, 0.0), time, size), swell(place + vec2(0.0, step_), time, size))) - here;
    // gusts wrinkle some places and leave the others flat
    float calm = (1.0 - 0.75 * smoothstep(0.05, 0.5, size)) * mix(0.25, 1.35, smoothstep(0.38, 0.62, kept(place * 0.09 + 0.02 * time, 0.02)));
    if (runs)
        calm = (1.0 - 0.6 * smoothstep(0.05, 0.5, size)) * (1.0 + 1.2 * min(pace, 2.5));
    vec3 n = normalize(vec3(-climb.x / step_ * RIPPLE * calm, 1.0, -climb.y / step_ * RIPPLE * calm));

    // the bottom, moved by the waves, then the colour of the water over it
    vec2 seen = place + (way.xz * 0.55 + n.xz * 1.5) * depth;
    float fine = layers(seen * 0.9, size), stones = layers(seen * 3.1, size * 3.1);
    vec3 bottom = mix(vec3(0.42, 0.38, 0.29), vec3(0.70, 0.66, 0.54), 0.55 * fine + 0.45 * stones);
    float net = 1.0 - smoothstep(0.0, 0.10, abs(kept(seen * 1.3 + vec2(0.12, 0.09) * time, size * 1.3) - kept(seen * 1.1 - vec2(0.10, 0.07) * time + 7.0, size * 1.1)));
    vec3 under = bottom * bottom * (0.55 + 0.95 * sun + 0.55 * net * sun * exp(-1.2 * depth) * smoothstep(0.03, 0.25, depth));
    float path = depth * (1.0 + 0.9 / max(-way.y, 0.25));
    vec3 left = exp(-path * mix(vec3(1.15, 0.30, 0.34), vec3(4.0, 5.0, 7.5), mud));
    // blue-green when it is clear, then olive, then the colour of clay
    vec3 body = mix(vec3(0.010, 0.112, 0.128), mix(vec3(0.085, 0.125, 0.055), vec3(0.300, 0.200, 0.105), smoothstep(0.30, 0.85, mud)), smoothstep(0.05, 0.40, mud));
    body *= (0.45 + 0.75 * sun) * (1.0 + 0.35 * mud * (kept(place * 0.16 + 0.015 * time, 0.02) - 0.5));
    vec3 day = 0.75 * SUNLIGHT / vec3(1.56, 1.34, 1.02) + 0.25 * SKYLIGHT / vec3(0.27, 0.34, 0.45);
    vec3 color = (under * left + body * (1.0 - exp(-path * mix(0.62, 4.0, mud)))) * day;

    // what it reflects: the picture of the scene seen from under the water, see render.py, or only the sky and the bank
    vec3 back = reflect(way, n);
    back.y = abs(back.y);
    vec3 mirror;
    if (param[1].y > 0.5)
    {
        vec4 end = vec4(position + 16.0 * vec3(back.x, -back.y, back.z), 1.0);
        float ahead = max(dot(vec4(param[4].w, param[5].w, param[6].w, param[7].w), end), 0.1);
        vec2 at = 0.5 + 0.5 * vec2(dot(vec4(param[4].x, param[5].x, param[6].x, param[7].x), end), dot(vec4(param[4].y, param[5].y, param[6].y, param[7].y), end)) / ahead;
        mirror = textureLod(image1, clamp(vec2(at.x, 1.0 - at.y), 0.002, 0.998), 0.0).rgb;
    }
    else
        mirror = heaven(back, 0.02);
    mirror *= mirror;
    vec2 from = (place - POND.xy) / vec2(1.35, 1.0), run = back.xz / vec2(1.35, 1.0);
    float a = dot(run, run), b = dot(from, run), c = dot(from, from) - (POND.z - 7.0) * (POND.z - 7.0);
    float t = (-b + sqrt(max(b * b - a * c, 0.0))) / max(a, 1e-4), high = t * back.y;
    vec2 bank = place + t * back.xz;
    float blades = kept(bank * 2.6, 0.05), tops = 0.55 + 0.9 * blades + 0.9 * smoothstep(0.45, 0.65, kept(bank * 0.12, 0.02));
    vec3 reed = mix(vec3(0.16, 0.22, 0.08), vec3(0.42, 0.48, 0.22), clamp(blades + 0.25 * high - 0.2, 0.0, 1.0));
    if (param[1].z < 0.5 && c < 0.0)       // not on a stream, which is far from these reeds
        mirror = mix(mirror, reed * reed * 1.4, (1.0 - smoothstep(tops - 0.25, tops, high)) * (1.0 - smoothstep(0.3, 0.7, mud)));
    float shine = 0.025 + 0.975 * pow(1.0 - max(dot(-way, n), 0.0), 5.0);
    color = mix(color, mirror, shine * smoothstep(0.0, 0.06, depth));
    color += day * vec3(1.0, 0.93, 0.78) * 1.6 * sun * pow(max(dot(back, SUN), 0.0), 420.0) * smoothstep(0.0, 0.1, depth);
    return hazy(screen(color), deep);
}
"""


def nature(pond, bank):
    """The text for a pond: its middle, and the metres from there to the trees."""
    return "const vec3 POND = vec3(%f, %f, %f);\n" % (*pond, bank) + NATURE
