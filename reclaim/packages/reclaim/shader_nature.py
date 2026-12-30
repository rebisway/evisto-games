"""Shader of the plants and of the water, put into the one of the scene, see shader.py."""

NATURE = """
// Matter of the plants, in the order of models_nature.py: dark, then light colour
const vec3 DARK[16] = vec3[16](vec3(0.21, 0.29, 0.12), vec3(0.30, 0.38, 0.16), vec3(0.14, 0.22, 0.13), vec3(0.22, 0.32, 0.13), vec3(0.27, 0.37, 0.15),
    vec3(0.34, 0.42, 0.19), vec3(0.43, 0.30, 0.58), vec3(0.86, 0.86, 0.82), vec3(0.88, 0.68, 0.12), vec3(0.70, 0.36, 0.50),
    vec3(0.28, 0.24, 0.20), vec3(0.74, 0.72, 0.67), vec3(0.46, 0.31, 0.22), vec3(0.22, 0.36, 0.17), vec3(0.22, 0.16, 0.12),
    vec3(0.42, 0.41, 0.39));
const vec3 LIGHT[16] = vec3[16](vec3(0.47, 0.54, 0.24), vec3(0.58, 0.63, 0.30), vec3(0.33, 0.43, 0.24), vec3(0.47, 0.56, 0.26), vec3(0.58, 0.63, 0.31),
    vec3(0.58, 0.62, 0.33), vec3(0.68, 0.54, 0.82), vec3(1.00, 1.00, 0.97), vec3(1.00, 0.86, 0.25), vec3(0.88, 0.58, 0.70),
    vec3(0.46, 0.41, 0.34), vec3(0.95, 0.93, 0.89), vec3(0.70, 0.49, 0.34), vec3(0.44, 0.55, 0.27), vec3(0.35, 0.26, 0.19),
    vec3(0.70, 0.68, 0.64));

// The noise as it is in the picture
float kept(vec2 p, float size)
{
    return textureLod(image0, (fract(p / CELLS) * CELLS * TEXELS + GUARD) / (CELLS * TEXELS + 2.0 * GUARD), max(0.0, log2(size * TEXELS))).r;
}
vec3 heaven(vec3 way, float size)
{
    float up = max(way.y, 0.0);
    vec3 blue = mix(SKY, vec3(0.36, 0.55, 0.75), 1.0 - exp(-5.0 * up));
    vec2 cloud = way.xz / (up + 0.12) * 1.6;
    float cover = smoothstep(0.48, 0.80, layers(cloud * vec2(1.0, 1.7) + 3.0, size));
    return mix(blue, vec3(0.90, 0.92, 0.93), 0.75 * cover * smoothstep(0.02, 0.22, up));
}
vec4 plant(vec3 position, vec3 n, vec2 uv, float deep)
{
    int matter = clamp(int(uv.x), 0, 15);
    float vary = fract(uv.x), open_ = uv.y, sun = param[3].x, pixel = length(fwidth(position));
    float broad = kept(position.xz * 0.11 + 3.0, 0.1);
    vec3 color = mix(DARK[matter], LIGHT[matter], clamp(vary + 0.7 * (broad - 0.5), 0.0, 1.0));
    float through = 0.0;
    if (matter < 6)
    {
        color = mix(color, color * vec3(1.16, 1.02, 0.72), smoothstep(0.45, 0.80, kept(position.xz * 0.06 + 11.0, 0.1)));
        through = 0.38;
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
    float shade = mix(0.16, 1.0, open_);
    vec3 ahead = normalize(vec3(param[4].w, param[5].w, param[6].w));
    float facing = max(0.72 * dot(n, SUN) + 0.28, 0.0);
    vec3 light = vec3(1.36, 1.24, 1.05) * facing * sun * shade * shade
               + vec3(0.34, 0.39, 0.46) * shade * (0.45 + 0.55 * sun) * (0.70 + 0.30 * n.y);
    vec3 shown = color * color * light * 1.5;
    // the sun through the leaves, when it is ahead
    shown += color * color * vec3(1.5, 1.35, 0.45) * through * shade * sun * pow(max(dot(ahead, SUN) * 0.5 + 0.5, 0.0), 4.0);
    return hazy(screen(shown), deep);
}
float swell(vec2 p, float time, float size)
{
    return 0.60 * kept(p * 0.55 + vec2(0.16, 0.10) * time, size * 0.55) + 0.28 * kept(p.yx * 1.7 - vec2(0.21, -0.13) * time, size * 1.7)
         + 0.12 * kept(p * 4.6 + vec2(-0.33, 0.27) * time, size * 4.6);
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
    float calm = 1.0 - 0.75 * smoothstep(0.05, 0.5, size);
    vec3 n = normalize(vec3(-climb.x / step_ * 0.055 * calm, 1.0, -climb.y / step_ * 0.055 * calm));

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

    // what it reflects: the line of the trees, found on a circle around the pond
    vec3 back = reflect(way, n);
    back.y = abs(back.y);
    vec2 from = (place - POND.xy) / vec2(1.35, 1.0), run = back.xz / vec2(1.35, 1.0);
    float a = dot(run, run), b = dot(from, run), c = dot(from, from) - POND.z * POND.z;
    float t = (-b + sqrt(max(b * b - a * c, 0.0))) / max(a, 1e-4);
    vec2 bank = normalize(from + t * run);
    float around = atan(bank.y, bank.x), high = t * back.y;
    float tops = 2.0 + 9.5 * smoothstep(0.30, 0.62, kept(vec2(around * 2.6 + 9.0, 4.0), 0.03)) * smoothstep(-0.9, 0.2, bank.x - bank.y) + 3.0 * (kept(vec2(around * 12.0, high * 0.5), 0.05) - 0.5);
    float tree = 1.0 - smoothstep(tops - 0.5, tops + 0.5, high);
    vec3 wood = mix(vec3(0.12, 0.19, 0.07), vec3(0.36, 0.45, 0.17), kept(vec2(around * 9.0 + 3.0, high * 0.45), 0.05));
    vec3 mirror = heaven(back, 0.03);
    mirror = mix(mirror * mirror, wood * wood * 0.9, tree);
    float shine = 0.025 + 0.975 * pow(1.0 - max(dot(-way, n), 0.0), 5.0);
    color = mix(color, mirror, shine * smoothstep(0.0, 0.06, depth));
    color += vec3(1.0, 0.93, 0.78) * 1.6 * sun * pow(max(dot(back, SUN), 0.0), 420.0) * smoothstep(0.0, 0.1, depth);
    return hazy(screen(color), deep);
}
"""


def nature(pond, bank, level):
    """The text for a pond: its middle, the metres from there to the trees, and the altitude of the water."""
    return "const vec3 POND = vec3(%f, %f, %f);\nconst float LEVEL = %f;\n" % (*pond, bank, level) + NATURE
