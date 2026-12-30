"""Shader of the plants and of the water, put into the one of the scene, see shader.py."""

NATURE = """
// Matter of the plants, in the order of models_nature.py: dark, then light colour
const vec3 DARK[17] = vec3[17](vec3(0.22, 0.29, 0.13), vec3(0.30, 0.36, 0.17), vec3(0.14, 0.22, 0.13), vec3(0.22, 0.32, 0.13), vec3(0.27, 0.37, 0.15),
    vec3(0.34, 0.42, 0.19), vec3(0.43, 0.30, 0.58), vec3(0.86, 0.86, 0.82), vec3(0.88, 0.68, 0.12), vec3(0.70, 0.36, 0.50),
    vec3(0.28, 0.24, 0.20), vec3(0.74, 0.72, 0.67), vec3(0.46, 0.31, 0.22), vec3(0.22, 0.36, 0.17), vec3(0.22, 0.16, 0.12),
    vec3(0.42, 0.41, 0.39), vec3(0.58, 0.50, 0.32));
const vec3 LIGHT[17] = vec3[17](vec3(0.43, 0.48, 0.24), vec3(0.50, 0.54, 0.30), vec3(0.32, 0.39, 0.25), vec3(0.42, 0.49, 0.26), vec3(0.56, 0.59, 0.32),
    vec3(0.58, 0.62, 0.33), vec3(0.68, 0.54, 0.82), vec3(1.00, 1.00, 0.97), vec3(1.00, 0.86, 0.25), vec3(0.88, 0.58, 0.70),
    vec3(0.46, 0.41, 0.34), vec3(0.95, 0.93, 0.89), vec3(0.70, 0.49, 0.34), vec3(0.44, 0.55, 0.27), vec3(0.35, 0.26, 0.19),
    vec3(0.70, 0.68, 0.64), vec3(0.80, 0.73, 0.52));

// The noise as it is in the picture
float kept(vec2 p, float size)
{
    return textureLod(image0, (fract(p / CELLS) * CELLS * TEXELS + GUARD) / (CELLS * TEXELS + 2.0 * GUARD), max(0.0, log2(size * TEXELS))).r;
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
    int matter = clamp(int(uv.x), 0, 16);
    bool tree = matter < 4;
    float vary = fract(uv.x), open_ = tree ? floor(uv.y) / 14.0 : uv.y, sun = param[3].x * (tree ? fract(uv.y) : uv.y * uv.y), pixel = length(fwidth(position));
    float broad = kept(position.xz * 0.11 + 3.0, 0.1);
    vec3 color = mix(DARK[matter], LIGHT[matter], clamp(vary + 0.7 * (broad - 0.5), 0.0, 1.0));
    float through = 0.0;
    if (matter < 6)
    {
        color = mix(color, color * vec3(1.12, 1.00, 0.80), smoothstep(0.45, 0.80, kept(position.xz * 0.06 + 11.0, 0.1)));
        through = tree ? 0.40 : 0.36;
    }
    else if (matter < 10)
        through = 0.35;
    else if (matter == 10 || matter == 12)      // bark, split along the trunk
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
        color = mix(color, mix(vec3(0.27, 0.34, 0.15), vec3(0.45, 0.50, 0.24), spots), smoothstep(0.55, 0.85, n.y + 0.9 * (grain - 0.5)) * 0.85);
        n = bumped(position, n, 0.05 * grain + 0.012 * spots, 1.0 - smoothstep(0.02, 0.15, pixel));
    }
    vec3 way = normalize(position - seeing());
    float facing = matter < 10 || matter == 16 ? max(0.70 * dot(n, SUN) + 0.30, 0.0) : max(dot(n, SUN), 0.0), against = max(dot(way, SUN), 0.0);
    vec3 light = SUNLIGHT * facing * sun + SKYLIGHT * mix(0.10, 1.0, open_) * (0.70 + 0.30 * n.y);
    vec3 leaf = color * color;
    vec3 shown = leaf * light * 1.5;
    // the sun through the leaves, stronger when it is ahead, and what they throw back to each other
    shown += leaf * vec3(1.35, 1.30, 0.50) * through * sun * (0.22 + 1.6 * against * against * against);
    shown += leaf * leaf * vec3(0.9, 1.0, 0.5) * through * open_;
    // the sky on the waxed face of a leaf
    if (matter < 6)
        shown += (vec3(1.0, 0.95, 0.84) * 0.30 * sun * pow(max(dot(n, normalize(SUN - way)), 0.0), 14.0) + SKYLIGHT * 0.05 * open_) * (0.4 + 0.6 * vary);
    return hazy(screen(shown), deep);
}
const float RIPPLE = 0.036;
float swell(vec2 p, float time, float size)
{
    return 0.60 * kept(p * 0.55 + vec2(0.16, 0.10) * time, size * 0.55) + 0.28 * kept(p.yx * 1.7 - vec2(0.21, -0.13) * time, size * 1.7)
         + 0.12 * kept(p * 4.6 + vec2(-0.33, 0.27) * time, size * 4.6);
}
// A tree on the way of a reflection. at: place, middle and radius; shape: half height, kind, 1 for a cone, radius of the trunk.
// seen_: metres to the nearest one, place on it, its noise; kind_: 5 and more for a trunk
void crown(vec4 at, vec4 shape, float number, vec2 place, vec2 ahead, float climb, inout vec4 seen_, inout float kind_)
{
    vec2 to = at.xz - place;
    float along = dot(to, ahead), off = to.x * ahead.y - to.y * ahead.x;
    if (along < 0.0 || along > seen_.x || abs(off) > 1.25 * at.w)
        return;
    float y = LEVEL + climb * along - at.y;
    vec2 q = vec2(off / at.w, y / shape.x);
    if (abs(q.y) < 1.25)
    {
        float puff = kept(vec2(off, y) * 0.75 + number, 0.03);
        float out_ = shape.z > 0.5 ? abs(q.x) + 0.45 * (puff - 0.5) - 0.5 + 0.5 * q.y : length(q) + 0.9 * (puff - 0.5) - 1.0;
        if (out_ < 0.0 && abs(q.y) < 1.1)
        {
            seen_ = vec4(along, q, puff);
            kind_ = shape.y;
            return;
        }
    }
    if (y < 0.0 && abs(off) < shape.w)
    {
        seen_.x = along;
        kind_ = 5.0 + shape.y;
    }
}
// Still water: its bottom through a depth of uv.x metres, the sky and the trees of its banks on it.
// param[3]: place of the eye, then the time
vec4 water(vec3 position, vec2 uv, float deep)
{
    vec3 way = normalize(position - param[3].xyz);
    vec2 place = position.xz;
    float time = param[3].w, size = max(length(fwidth(place)), 1e-4), depth = max(uv.x, 0.0), sun = uv.y;
    float step_ = max(0.10, 1.5 * size), here = swell(place, time, size);
    vec2 climb = vec2(swell(place + vec2(step_, 0.0), time, size), swell(place + vec2(0.0, step_), time, size)) - here;
    // gusts wrinkle some places and leave the others flat
    float calm = (1.0 - 0.75 * smoothstep(0.05, 0.5, size)) * mix(0.25, 1.35, smoothstep(0.38, 0.62, kept(place * 0.09 + 0.02 * time, 0.02)));
    vec3 n = normalize(vec3(-climb.x / step_ * RIPPLE * calm, 1.0, -climb.y / step_ * RIPPLE * calm));

    // the bottom, moved by the waves, then the colour of the water over it
    vec2 seen = place + (way.xz * 0.55 + n.xz * 1.5) * depth;
    float fine = layers(seen * 0.9, size), stones = layers(seen * 3.1, size * 3.1);
    vec3 bottom = mix(vec3(0.42, 0.38, 0.29), vec3(0.70, 0.66, 0.54), 0.55 * fine + 0.45 * stones);
    float net = 1.0 - smoothstep(0.0, 0.10, abs(kept(seen * 1.3 + vec2(0.12, 0.09) * time, size * 1.3) - kept(seen * 1.1 - vec2(0.10, 0.07) * time + 7.0, size * 1.1)));
    vec3 under = bottom * bottom * (0.55 + 0.95 * sun + 0.55 * net * sun * exp(-1.2 * depth) * smoothstep(0.03, 0.25, depth));
    float path = depth * (1.0 + 0.9 / max(-way.y, 0.25));
    vec3 left = exp(-path * vec3(1.15, 0.30, 0.34));
    vec3 body = vec3(0.010, 0.112, 0.128) * (0.45 + 0.75 * sun);
    vec3 color = under * left + body * (1.0 - exp(-path * 0.62));

    // what it reflects: the sky, the grass of the bank, then the trees one by one
    vec3 back = reflect(way, n);
    back.y = abs(back.y);
    vec2 from = (place - POND.xy) / vec2(1.35, 1.0), run = back.xz / vec2(1.35, 1.0);
    float a = dot(run, run), b = dot(from, run), c = dot(from, from) - (POND.z - 7.0) * (POND.z - 7.0);
    float t = (-b + sqrt(max(b * b - a * c, 0.0))) / max(a, 1e-4), high = t * back.y;
    vec2 bank = place + t * back.xz;
    vec3 mirror = heaven(back, 0.02);
    mirror *= mirror;
    float flat_ = max(length(back.xz), 1e-3), climb_ = back.y / flat_;
    vec2 ahead = back.xz / flat_;
    vec4 seen_ = vec4(1e6, 0.0, 0.0, 0.0);
    float kind_ = -1.0;
    // CROWNS
    if (kind_ > 4.5)
        mirror = kind_ == 6.0 ? vec3(0.50, 0.48, 0.42) : vec3(0.09, 0.065, 0.045);
    else if (kind_ > -0.5)
    {
        int kind = kind_ == 3.0 ? 2 : kind_ == 4.0 ? 3 : int(kind_);
        vec3 leaf = mix(DARK[kind], LIGHT[kind], clamp(1.6 * seen_.w - 0.35, 0.0, 1.0));
        float lit_ = clamp(0.35 + 0.45 * seen_.z + 0.5 * seen_.y * (ahead.y * SUN.x - ahead.x * SUN.z) - 0.4 * dot(ahead, SUN.xz) + 1.1 * (seen_.w - 0.5), 0.0, 1.0);
        mirror = leaf * leaf * 1.5 * (SUNLIGHT * 0.75 * lit_ + SKYLIGHT * (0.35 + 0.3 * seen_.z));
    }
    float blades = kept(bank * 2.6, 0.05), tops = 0.55 + 0.9 * blades + 0.9 * smoothstep(0.45, 0.65, kept(bank * 0.12, 0.02));
    vec3 reed = mix(vec3(0.16, 0.22, 0.08), vec3(0.42, 0.48, 0.22), clamp(blades + 0.25 * high - 0.2, 0.0, 1.0));
    mirror = mix(mirror, reed * reed * 1.4, 1.0 - smoothstep(tops - 0.25, tops, high));
    float shine = 0.025 + 0.975 * pow(1.0 - max(dot(-way, n), 0.0), 5.0);
    color = mix(color, mirror, shine * smoothstep(0.0, 0.06, depth));
    color += vec3(1.0, 0.93, 0.78) * 1.6 * sun * pow(max(dot(back, SUN), 0.0), 420.0) * smoothstep(0.0, 0.1, depth);
    return hazy(screen(color), deep);
}
"""


def nature(pond, bank, level, crowns):
    """The text for a pond: its middle, the metres from there to the trees, the altitude of the water, and the trees
    it reflects, see plants.mirrored."""
    # one call for each: drivers are very slow to read an array of constants in a loop
    calls = "\n    ".join("crown(vec4(%.2f, %.2f, %.2f, %.2f), vec4(%.2f, %.1f, %.1f, %.2f), %.1f, place, ahead, climb_, seen_, kind_);" % (*at, *shape, 5.3 * k)
                         for k, (at, shape) in enumerate(crowns))
    return "const vec3 POND = vec3(%f, %f, %f);\nconst float LEVEL = %f;\n" % (*pond, bank, level) + NATURE.replace("// CROWNS", calls)
