"""Shader of the scene: ground, rock, sky and things, with the light of the sun and the haze."""

# param[1].x: 0 relief, up to 0.125 shadow on the ground, see shadows.py, 0.2 fire, see shader_fire.py, 0.25 things of the game, 0.28 inhabitants, see shader_people.py, 0.5 stones, 0.75 tufts, 1 sky
# param[1].z of the relief: altitude of the pond, see render.py, 0 without water
# param[1].y of the relief: radius of the brush, 25.5 m for 1; its centre then takes the place of the cell under the pointer
# param[3] of the things: x light of the sun, y -1 for a layer on the ground, or mark, from 0 to 1, 2 bright without light, 3 and more colour of an inhabitant
# param[3] of the stones and tufts: x light of the sun
# The picture of the noise, which goes round past its edges: cells along its side, and texels along a cell
CELLS, TEXELS = 30, 32
SHADER = """
const float CELLS = %d.0, TEXELS = %d.0;
const vec3 SUN = vec3(%f, %f, %f);
const float SIZE = %f, CELL = %f;
// LAND
const int OCTAVES = %d;
const bool CLOSE = %s, CAST = %s;
const int PAINT_COUNT = %d;
const vec4 PAINTS[PAINT_COUNT] = vec4[PAINT_COUNT](%s);
// Colours of the light, those of the day until hour_() has read what time it is
vec3 SKY = vec3(0.700, 0.775, 0.830), SUNLIGHT = vec3(1.56, 1.34, 1.02), SKYLIGHT = vec3(0.27, 0.34, 0.45);
// How dark, how red, how overcast and how full of sand it is, from 0 to 1; light of the fire of the camp on the point which is drawn
float dark = 0.0, red = 0.0, grey = 0.0, sand = 0.0;
vec3 glow = vec3(0.0);
const vec3 HEARTH = vec3(%s);
// The hour and the weather are hidden in the direction of the light, see sky.py
void hour_(vec3 position, vec3 n)
{
    const float LEAN = %s, FLAT = 1.0 - SUN.y * SUN.y;
    // both turns are so small that their sine is enough
    float hour = ((param[0].y - SUN.y) / (sqrt(FLAT) * LEAN) - 0.1) / 0.8, cover = ((param[0].x * SUN.z - param[0].z * SUN.x) / (FLAT * LEAN) - 0.1) / 0.8 * 2.0;
    if (hour < -0.05 || hour > 1.05 || cover < -0.1 || cover > 2.1)
        return;
    hour = clamp(hour, 0.0, 1.0) * 24.0;
    if (hour > 8.4 && hour < 16.8 && cover < 0.02)
        return;
    dark = max(smoothstep(19.6, 21.6, hour), 1.0 - smoothstep(4.6, 6.4, hour));
    red = max(smoothstep(16.8, 19.0, hour) * (1.0 - smoothstep(19.8, 21.2, hour)), smoothstep(4.8, 6.0, hour) * (1.0 - smoothstep(6.6, 8.4, hour)));
    grey = cover > 1.004 ? 0.0 : clamp(cover, 0.0, 1.0);
    sand = clamp(cover - 1.0, 0.0, 1.0);
    SUNLIGHT = mix(mix(SUNLIGHT, vec3(1.62, 0.92, 0.46), red), vec3(0.150, 0.205, 0.330), dark) * (1.0 - 0.72 * max(grey, sand));
    SKYLIGHT = mix(mix(SKYLIGHT, vec3(0.34, 0.29, 0.38), red), vec3(0.060, 0.085, 0.150), dark) * (1.0 + 0.45 * grey);
    SKY = mix(mix(SKY, vec3(0.900, 0.690, 0.530), 0.85 * red), vec3(0.075, 0.105, 0.175), dark);
    SKY = mix(SKY, vec3(0.560, 0.600, 0.640) * (1.0 - 0.82 * dark), 0.8 * grey);
    SKYLIGHT = mix(SKYLIGHT, vec3(0.46, 0.33, 0.19) * (1.0 - 0.8 * dark), sand);
    SKY = mix(SKY, vec3(0.760, 0.610, 0.430) * (1.0 - 0.8 * dark), sand);
    float night = max(dark, 0.45 * red);
    if (night > 0.0)
    {
        vec3 way = HEARTH - position;
        float away = dot(way, way), flicker = 0.88 + 0.12 * sin(9.0 * param[0].w + 2.0 * sin(5.3 * param[0].w));
        glow = vec3(2.10, 0.92, 0.32) * night * flicker * (0.25 + 0.75 * max(dot(n, way / sqrt(away)), 0.0)) / (0.6 + 0.10 * away) * smoothstep(900.0, 200.0, away);
    }
}
// Part of the sun left by the true shadows
float cast_()
{
    return CAST ? sunlight() : 1.0;
}
float hash(vec2 p)
{
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
// Smooth noise with gradients on a grid, mostly between 0.2 and 0.8; it comes back after `period` cells
float knot(vec2 i, vec2 f, vec2 o, float period)
{
    float a = 6.2832 * hash(mod(i + o, period));
    return dot(vec2(cos(a), sin(a)), f - o);
}
float value(vec2 p, float period)
{
    vec2 i = floor(p), f = fract(p);
    vec2 t = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    return 0.5 + 0.75 * mix(mix(knot(i, f, vec2(0, 0), period), knot(i, f, vec2(1, 0), period), t.x),
                            mix(knot(i, f, vec2(0, 1), period), knot(i, f, vec2(1, 1), period), t.x), t.y);
}
// Layers of noise; those finer than a pixel fade out, so that nothing sparkles from afar.
// Close to the eye they are worked out, further they are read in the picture made by tools/make_noise.py
float layers(vec2 p, float size)
{
    float drawn = CLOSE ? smoothstep(0.7, 1.4, size * TEXELS) : 1.0, kept = 0.0;
    if (drawn > 0.0)
        kept = textureLod(image0, p / CELLS, max(0.0, log2(size * TEXELS))).r;
    if (drawn >= 1.0)
        return kept;
    float sum = 0.0, strength = 0.5, whole = 0.5 - exp2(float(-OCTAVES - 1)), period = CELLS;
    for (int k = 0; k < OCTAVES; k++)
    {
        sum += strength * mix(value(p, period), 0.5, smoothstep(0.2, 0.6, size));
        p = 2.0 * p + 17.0;
        period *= 2.0;
        size *= 2.0;
        strength *= 0.5;
    }
    return mix(clamp(0.5 + 1.35 * (sum - whole), 0.0, 1.0), kept, drawn);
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
// Noise of a wall, worked out only on the sides it is seen from
float faces(vec2 along_x, vec2 along_z, float side, float size)
{
    if (side <= 0.0)
        return layers(along_x, size);
    if (side >= 1.0)
        return layers(along_z, size);
    return mix(layers(along_x, size), layers(along_z, size), side);
}
vec3 lit(vec3 color, vec3 n, float sun, float sky)
{
    vec3 light = SUNLIGHT * max(dot(n, SUN), 0.0) * sun
               + SKYLIGHT * sky * sky * (0.62 + 0.38 * n.y) + vec3(0.11, 0.095, 0.075) * (1.0 - sky) * (1.0 - 0.8 * dark) + glow;
    return color * color * light * 1.5;
}
vec4 screen(vec3 color)
{
    // soft shoulder for the highlights, then back to the screen
    color = color * (1.0 + color * 0.12) / (1.0 + color * 0.55);
    color = sqrt(clamp(color * 1.25, 0.0, 1.0));
    return vec4(mix(color, color * color * (3.0 - 2.0 * color), 0.30) * 0.90 + 0.10 * dot(color, vec3(0.3, 0.6, 0.1)), 1.0);       // deeper shadows, as on a photo
}
vec4 hazy(vec4 color, float deep)
{
    return vec4(mix(color.rgb, SKY, 0.97 * (1.0 - exp(-max(deep - 50.0 * (1.0 - sand), 0.0) / mix(1300.0 - 850.0 * grey, 85.0, sand)))), 1.0);
}
// Normal of a surface raised by `bump` metres, from the difference between neighbouring pixels
vec3 bumped(vec3 position, vec3 n, float bump, float strength)
{
    vec3 dx = dFdx(position), dy = dFdy(position);
    vec3 r1 = cross(dy, n), r2 = cross(n, dx);
    float det = dot(dx, r1);
    vec3 slope = sign(det) * (dFdx(bump) * r1 + dFdy(bump) * r2);
    return normalize(max(abs(det), 1e-9) * n - slope * strength);
}
// A thin layer spread on the ground, see ground_view.py: `left` is what there is of it, `stones` the part of gravel
vec4 layer(vec3 position, vec3 n, vec3 color, float left, float stones, float deep)
{
    vec2 place = position.xz;
    float pixel = max(length(fwidth(place)), 1e-4), fine = layers(place * 0.9 + 13.0, pixel * 0.9), grit = layers(place * 5.0 + 7.0, pixel * 5.0);
    float full = smoothstep(0.34, 0.66, left + 0.55 * (fine - 0.5) + 0.55 * (grit - 0.5)) * smoothstep(0.0, 0.15, left);
    if (full < 0.01)
        discard;
    color *= 0.62 + 0.45 * grit + 0.30 * fine;
    if (stones > 0.5 && CLOSE)
    {
        vec2 stone = pebbles(place * 7.0, pixel * 7.0);
        color = mix(color, mix(vec3(0.50, 0.47, 0.43), vec3(0.80, 0.77, 0.71), stone.y), smoothstep(0.0, 0.3, stone.x));
    }
    return vec4(hazy(screen(lit(color, n, param[3].x * cast_(), 0.9)), deep).rgb, 0.94 * full);
}
// Things of the game: uv holds the paint, the tone and the place on the face, see shapes.py
vec4 thing(vec3 position, vec3 n, vec2 uv, float deep, vec4 what)
{
    if (what.y > 2.5)
        return vec4(what.y < 3.5 ? vec3(0.96, 0.62, 0.28) : what.y < 4.5 ? vec3(0.42, 0.72, 0.86) : vec3(0.70, 0.82, 0.42), 1.0);
    vec4 paint = PAINTS[clamp(int(uv.x), 0, PAINT_COUNT - 1)];
    if (what.y < -0.5)
        return layer(position, n, paint.rgb, (fract(uv.x) - 0.02) / 0.96, uv.y, deep);
    if (what.y > 1.5)
        return vec4(paint.rgb, 1.0);
    vec2 st = (fract(uv) - 0.02) / 0.96;
    float number = floor(uv.y), tone = mod(number, 16.0), matter = paint.w;
    vec3 color = paint.rgb * (0.60 + 0.05 * tone);
    vec2 shift = vec2(3.7, 5.3) * tone;
    float size = max(length(fwidth(uv)), 1e-4), pixel = length(fwidth(position)), gloss = 0.0, sharp = 20.0, bump = 0.0;
    // distance from the edges of a flat face, none on a round one
    float edge = number > 15.5 ? 1.0 : 2.0 * min(min(st.x, 1.0 - st.x) , 3.0 * min(st.y, 1.0 - st.y));
    if (matter > 4.5)           // skin
    {
        color *= 0.95 + 0.10 * layers(st * 6.0, size * 6.0);
        gloss = 0.10;
    }
    else if (matter > 3.5)      // plastic: creases which shine
    {
        float crease = layers(st * vec2(9.0, 4.0) + shift, size * 9.0);
        color *= 0.80 + 0.40 * crease;
        bump = 0.018 * crease;
        gloss = 0.55;
        sharp = 34.0;
    }
    else if (matter > 2.5)      // cloth: soft folds, worn threads
    {
        float fold = layers(st * vec2(3.0, 2.2) + shift, size * 3.0), thread = value(st * 90.0, 4096.0);
        color *= 0.80 + 0.36 * fold + 0.10 * (thread - 0.5) * (1.0 - smoothstep(0.002, 0.008, size));
        bump = min(0.030, 0.06 * pixel / size) * fold;      // in proportion to the piece
    }
    else if (matter > 1.5)      // metal: rust in patches and along the edges
    {
        float patches = layers(st * vec2(4.0, 5.0) + shift, size * 5.0);
        float rust = smoothstep(0.50, 0.66, patches + 0.10 * (1.0 - smoothstep(0.0, 0.25, edge)));
        color = mix(color * (0.90 + 0.20 * patches), mix(vec3(0.20, 0.14, 0.11), vec3(0.54, 0.30, 0.15), smoothstep(0.30, 0.75, layers(st * vec2(7.0, 11.0) + shift.yx, size * 11.0))), 0.80 * rust);
        bump = 0.004 * rust * patches;
        gloss = 0.60 * (1.0 - rust);
        sharp = 26.0;
    }
    else if (matter > 0.5)      // wood: fibres, cracks, worn edges
    {
        float fibre = layers(vec2(st.x * 9.0, st.y * 1.3) + shift, size * 6.0);
        float crack = 1.0 - smoothstep(0.0, 0.05, abs(layers(vec2(st.x * 5.0, st.y * 0.7) + shift.yx, size * 5.0) - 0.44));
        color *= (0.70 + 0.60 * fibre) * (1.0 - 0.45 * crack * (1.0 - smoothstep(0.02, 0.08, size)));
        color *= 0.72 + 0.28 * smoothstep(0.0, 0.10, edge);
        bump = (0.006 * fibre - 0.004 * crack) * (1.0 - smoothstep(0.012, 0.03, size));
    }
    else
        color *= 0.86 + 0.28 * layers(st * 7.0 + shift, size * 7.0);
    if (CLOSE)
        n = bumped(position, n, bump, 1.0 - smoothstep(0.01, 0.06, pixel));
    color = mix(color, vec3(1.0, 0.62, 0.16), what.y);
    float sun = what.x * cast_();
    vec3 shown = lit(color, n, sun, 0.66 + 0.34 * n.y);
    // shine of the sun, the eye being taken as far away
    vec3 ahead = normalize(vec3(param[4].w, param[5].w, param[6].w));
    shown += vec3(1.0, 0.94, 0.82) * gloss * 0.45 * sun * pow(max(dot(n, normalize(SUN - ahead)), 0.0), sharp);
    return hazy(screen(shown), deep);
}
// PEOPLE
// NATURE
vec4 shade(vec3 position, vec3 normal, vec2 uv)
{
    vec3 n = normalize(normal);
    hour_(position, n);
    // distance ahead of the eye, from the matrix of the camera
    float deep = dot(vec4(param[4].w, param[5].w, param[6].w, param[7].w), vec4(position, 1.0));
    vec2 place = position.xz;
    float kind = param[1].x;
    if (kind > 0.9)
    {
        // the sky, seen from the middle of its dome: haze at the horizon, thin clouds
        vec3 way = normalize(position);
        vec3 blue = heaven(way, length(fwidth(way.xz / (max(way.y, 0.0) + 0.12))));
        float near = max(dot(way, SUN), 0.0);
        return vec4(blue + mix(vec3(1.0, 0.90, 0.70), vec3(0.45, 0.50, 0.60), dark) * (0.12 * pow(near, 8.0) + 0.35 * pow(near, 180.0)) * (1.0 - 0.7 * dark) * (1.0 - max(grey, sand)), 1.0);
    }
    if (kind > 0.6 && kind < 0.7)
        return plant(position, n, uv, deep);
    if (kind > 0.4 && kind < 0.47)
        return water(position, normal, uv, deep);
    if (kind > 0.29 && kind < 0.30)
        return animal(position, normal, uv, deep);
    float broad = layers(place * 0.07 + 5.0, 0.05);
    if (kind > 0.6)
    {
        vec3 blade = mix(vec3(0.62, 0.57, 0.41), vec3(0.50, 0.44, 0.30), smoothstep(0.35, 0.65, broad + 0.3 * (uv.x - 0.5)));
        return hazy(screen(lit(blade * (0.55 + 0.55 * uv.y), n, param[3].x * cast_(), 0.55 + 0.45 * uv.y)), deep);
    }
    if (kind > 0.3)
    {
        float grain = value(position.xz * 4.0 + position.y * 3.0, 4096.0);
        return hazy(screen(lit(mix(vec3(0.54, 0.51, 0.46), vec3(0.74, 0.71, 0.65), grain), n, param[3].x * cast_(), 0.75 + 0.25 * n.y)), deep);
    }

    if (kind > 0.15 && kind < 0.22)
        return fire(normal, deep);
    if (kind > 0.15)
    {
        vec4 what = param[3];
        if (kind > 0.27)
            turned_(n, uv, what);
        return thing(position, n, uv, deep, what);      // called once: twice would halve the speed of the whole scene
    }
    // the shadow of a thing is a piece of ground, its light and its grass being in the colour
    vec2 light = uv;
    float ground_ = length(normal) - 2.0;
    if (kind > 0.0)
    {
        float under = 1.0 - smoothstep(0.35, 1.0, length(uv)), both = floor(param[1].z * 255.0 + 0.5);
        light = vec2(floor(both / 16.0) / 15.0 * (1.0 - 0.80 * under), mod(both, 16.0) / 15.0 * (1.0 - 0.30 * under));
        ground_ = clamp((kind * 255.0 - 20.0) / 12.0, -1.0, 1.0);
    }

    float bare = max(ground_, 0.0), alive = max(-ground_, 0.0);
    float pixel = max(length(fwidth(position)), 1e-4);
    float fine = layers(place * 0.9, pixel * 0.9);
    float grit = layers(place * 5.0, pixel * 5.0);
    // the walls are seen from two sides, blended where they turn; the flat ground does without their noise
    float side = smoothstep(0.35, 0.65, abs(n.x) / (abs(n.x) + abs(n.z) + 1e-4)), wall = 1.0 - smoothstep(0.94, 0.98, n.y);
    float rough = 0.5, clefts = 0.5;
    if (wall > 0.0)
    {
        rough = mix(0.5, faces(position.xy * vec2(0.55, 1.5), position.zy * vec2(0.55, 1.5) + 9.0, side, pixel * 1.5), wall);
        clefts = mix(0.5, faces(position.xy * vec2(1.5, 0.35) + 40.0, position.zy * vec2(1.5, 0.35) + 60.0, side, pixel * 1.5), wall);
    }
    float steep = 1.0 - smoothstep(0.66, 0.86, n.y + 0.30 * (fine - 0.5));
    float top = 1.0 - smoothstep(0.25, 0.75, bare + 0.5 * (fine - 0.5));
    // pebbles only where they can be told apart and are not covered
    float strewn = CLOSE && pixel < 0.14 ? smoothstep(0.35, 0.60, fine) * (1.0 - 0.75 * top) * (1.0 - steep) * (1.0 - smoothstep(0.1, 0.4, alive)) * (ASH > 1.5 ? 1.0 - 0.85 * smoothstep(0.3, 0.7, bare) : 1.0) : 0.0;
    vec2 stones = strewn > 0.0 ? pebbles(place * 3.2, pixel * 3.2) : vec2(0.0, 0.5);
    stones.x *= strewn;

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
    strata = mix(strata, mix(vec3(0.62, 0.55, 0.47), vec3(0.86, 0.76, 0.62), smoothstep(0.35, 0.65, clefts)), min(ASH, 1.0));       // brown earth in a burnt forest
    rock *= strata;
    rock = mix(rock, vec3(0.56, 0.44, 0.33), 0.40 * smoothstep(0.55, 0.75, clefts) * smoothstep(0.40, 0.65, broad));

    // pale dust and pebbles on the benches, damp clay at the bottom
    float mottled = 0.6 * fine + 0.4 * broad;
    vec3 dust = mix(vec3(0.54, 0.50, 0.44), vec3(0.72, 0.68, 0.61), smoothstep(0.25, 0.75, 0.75 * mottled + 0.25 * grit));
    vec3 clay = mix(vec3(0.30, 0.27, 0.23), vec3(0.44, 0.39, 0.33), 0.6 * fine + 0.4 * grit);
    // desert: dry earth in patches, its crust cracked, sand blown over it
    vec3 grass = mix(vec3(0.57, 0.46, 0.34), vec3(0.72, 0.61, 0.46), smoothstep(0.2, 0.8, 0.55 * mottled + 0.45 * grit));
    // the crust shows where the wind has swept, along long soft tongues; the sand between them has ripples
    vec2 swept = vec2(0.80 * place.x + 0.60 * place.y, 0.80 * place.y - 0.60 * place.x);
    float tongues = 0.65 * kept(swept * vec2(0.045, 0.13) + 60.0, pixel * 0.13) + 0.35 * kept(place * 0.31 + 20.0, pixel * 0.31);
    float crust = smoothstep(0.38, 0.66, tongues);
    float ripple = sin(6.2832 * (swept.x * 1.9 + 1.6 * fine + 0.8 * grit)) * (1.0 - crust) * (1.0 - smoothstep(0.05, 0.20, pixel));
    float crack = (1.0 - smoothstep(0.0, 0.045, abs(layers(place * 1.7 + 80.0, pixel * 1.7) - 0.5))) * crust * (1.0 - smoothstep(0.03, 0.20, pixel));
    grass = mix(grass * mix(vec3(1.0), vec3(0.90, 0.86, 0.84), broad), vec3(0.74, 0.645, 0.50), 0.50 * (1.0 - crust)) * (1.0 - 0.30 * crack) * (1.0 + 0.035 * ripple);
    if (ASH > 0.0)
    {
        // a burnt forest: brown earth, charcoal in patches, pale ash in the hollows of the noise
        float coal = smoothstep(0.42, 0.70, 0.55 * tongues + 0.45 * fine), pale = smoothstep(0.55, 0.80, kept(place * 0.17 + 7.0, pixel * 0.17)) * (1.0 - coal);
        vec3 burnt = mix(vec3(0.40, 0.33, 0.26), vec3(0.50, 0.43, 0.35), grit);
        burnt = mix(burnt, mix(vec3(0.17, 0.155, 0.145), vec3(0.28, 0.26, 0.245), grit), 0.80 * coal);
        burnt = mix(burnt, mix(vec3(0.54, 0.52, 0.49), vec3(0.66, 0.64, 0.61), grit), 0.55 * pale);
        grass = mix(grass, burnt * (1.0 - 0.25 * crack), min(ASH, 1.0));
    }
    if (ASH > 2.5)
    {
        // a landfill: trodden clay with thin dry grass, and the waste itself: grey earth full of small coloured things
        vec3 clay_ = mix(vec3(0.46, 0.38, 0.27), vec3(0.58, 0.49, 0.36), grit);
        grass = mix(clay_, mix(vec3(0.44, 0.42, 0.25), vec3(0.58, 0.54, 0.34), grit), 0.55 * smoothstep(0.40, 0.66, 0.5 * tongues + 0.5 * broad)) * (1.0 - 0.20 * crack);
        float seen_ = 1.0 - smoothstep(0.25, 1.1, pixel), what_, part_;
        // scraps of all shapes: cells whose sides are bent, turned another way for the smaller ones
        vec2 bent = place + 0.55 * vec2(layers(place * 1.9 + 3.0, pixel * 1.9), layers(place.yx * 1.7 + 41.0, pixel * 1.7)) + 0.16 * vec2(grit, fine);
        vec2 large = mat2(0.8, 0.6, -0.6, 0.8) * bent * vec2(1.7, 2.9), small_ = mat2(0.4, 0.92, -0.92, 0.4) * bent * vec2(5.2, 3.6);
        bool upper = hash(floor(large) + 2.0) < 0.38;
        vec2 in_ = abs(fract(upper ? large : small_) - 0.5);
        what_ = hash(floor(upper ? large : small_) + 11.0);
        part_ = (1.0 - smoothstep(0.30, 0.46, max(in_.x, in_.y) + 0.22 * (grit - 0.5))) * step(hash(floor(upper ? large : small_) + 29.0), 0.72);
        vec3 rag = what_ < 0.22 ? vec3(0.74, 0.73, 0.69) : what_ < 0.36 ? vec3(0.24, 0.36, 0.46) : what_ < 0.50 ? vec3(0.55, 0.33, 0.20) : what_ < 0.62 ? vec3(0.16, 0.16, 0.17) : what_ < 0.72 ? vec3(0.60, 0.50, 0.22) : vec3(0.40, 0.36, 0.30);
        vec3 heap_ = mix(vec3(0.33, 0.30, 0.26), vec3(0.47, 0.43, 0.37), mottled);
        dust = mix(heap_, rag * (0.65 + 0.5 * grit), 0.70 * part_ * seen_ + 0.30 * (1.0 - seen_) * smoothstep(0.4, 0.7, fine));
        dust = mix(vec3(0.36, 0.31, 0.24) * (0.75 + 0.5 * mottled), dust, smoothstep(30.3, 30.8, position.y));         // the basin and the brook keep their mud
        rock = mix(rock, dust, 0.85);       // the steep sides of the heap are waste too
    }
    else if (ASH > 1.5)
    {
        // the ground of a plant: cinders and gravel, rust where the iron has lain
        float cinder = smoothstep(0.35, 0.70, 0.5 * tongues + 0.5 * fine), iron = smoothstep(0.58, 0.78, kept(place * 0.11 + 31.0, pixel * 0.11));
        vec3 slag = mix(mix(vec3(0.47, 0.43, 0.37), vec3(0.58, 0.53, 0.46), grit), mix(vec3(0.30, 0.28, 0.27), vec3(0.42, 0.40, 0.38), grit), 0.75 * cinder);
        grass = mix(slag, vec3(0.50, 0.31, 0.20) * (0.8 + 0.4 * grit), 0.55 * iron) * (1.0 - 0.20 * crack);
        // the yards: slabs of concrete, their joints, stains of oil
        vec2 slab = abs(fract(place / 5.0) - 0.5);
        float joint_ = smoothstep(0.5 - 0.006 - pixel * 0.1, 0.5, max(slab.x, slab.y)) * (1.0 - smoothstep(0.3, 1.2, pixel));
        float tone_ = hash(floor(place / 5.0)), stain = smoothstep(0.60, 0.80, kept(place * 0.21 + 50.0, pixel * 0.21));
        vec3 concrete = mix(vec3(0.40, 0.395, 0.375), vec3(0.55, 0.54, 0.51), 0.5 * tone_ + 0.5 * mottled) * (0.92 + 0.14 * grit);
        concrete = mix(concrete, vec3(0.33, 0.29, 0.26), 0.55 * stain);
        // the basin and the canal keep their mud
        dust = mix(vec3(0.36, 0.31, 0.25) * (0.75 + 0.5 * mottled), concrete * (1.0 - 0.40 * joint_) * (1.0 - 0.30 * crack), smoothstep(30.1, 30.5, position.y));
    }
    // living meadow, then the mud of the shore
    float lush = smoothstep(0.15, 0.60, alive + 0.5 * (fine - 0.5));
    vec3 meadow = mix(vec3(0.24, 0.31, 0.14), vec3(0.45, 0.49, 0.25), smoothstep(0.2, 0.8, 0.4 * grit + 0.3 * fine + 0.3 * broad));
    meadow *= mix(0.66, 1.0, smoothstep(0.010, 0.05, pixel));       // the blades are drawn near the eye
    grass = mix(grass, meadow * GROWN, lush);
    if (ASH < 1.5)
        dust *= mix(vec3(1.0), strata, 0.55);
    dust = mix(dust, dust * vec3(0.66, 0.59, 0.52) * (0.72 + 0.50 * fine), ASH * step(ASH, 1.5));
    vec3 ground = mix(clay, dust, smoothstep(0.4, 3.2, position.y + 1.8 * (fine - 0.5)));
    float level = kind > 0.0 || param[1].z == 0.0 ? -1e3 : 25.0 + 10.0 * (param[1].z * 255.0 - 1.0) / 254.0;
    float wet = 1.0 - smoothstep(5.0, 12.0, length((place - POND.xy) / vec2(1.4, 1.0)) - POND.z + 9.0);
    if (wet > 0.0)
    {
        wet *= 1.0 - smoothstep(-0.02, 0.22, position.y - level + 0.20 * (fine - 0.5));
        ground = mix(ground, mix(vec3(0.42, 0.38, 0.29), vec3(0.70, 0.66, 0.54), grit), wet);
        ground *= 1.0 - 0.35 * wet;
        grass = mix(grass, ground, 0.85 * wet);
    }
    // the leaves let spots of sun through
    if (CAST)
        light.x *= cast_();
    else
        light.x = mix(light.x, light.x * smoothstep(0.25, 0.75, 0.55 * light.x + layers(place * 1.6 + 30.0, pixel * 1.6)) * 1.25, lush * (1.0 - smoothstep(0.7, 0.98, light.x)));
    ground = mix(ground, grass, top);
    ground = mix(ground, mix(vec3(0.50, 0.47, 0.43), vec3(0.78, 0.76, 0.71), stones.y), smoothstep(0.0, 0.35, stones.x));
    vec3 color = mix(ground, rock, steep);

    // small bumps, from the slope of the noise between neighbouring pixels
    if (CLOSE)
    {
        float bump = mix(0.045 * grit + 0.05 * stones.x + 0.012 * ripple * top * (1.0 - lush), 0.42 * rough + 0.20 * clefts - 0.06 * joint - 0.03 * cleft, steep);
        n = bumped(position, n, bump, 1.0 - smoothstep(0.08, 0.35, pixel));
    }
    color = lit(color, n, light.x, light.y);

    vec2 at = place / CELL;
    float hair = length(fwidth(at));
    vec2 chosen = abs(at - param[3].zw - 0.5);
    color = mix(color, vec3(0.95, 0.56, 0.14), 0.38 * step(max(chosen.x, chosen.y), 0.5));
    color = mix(color, vec3(1.00, 0.66, 0.20), outline(at, param[3].zw, max(0.06, 1.2 * hair), hair));
    if (param[1].y > 0.0)
    {
        float radius = 25.5 * param[1].y, away = length(place - param[3].xy * CELL), line = max(0.10, 1.5 * pixel);
        color = mix(color, vec3(1.00, 0.72, 0.25), 0.14 * step(away, radius));
        color = mix(color, vec3(1.00, 0.80, 0.40), 1.0 - smoothstep(line, line + pixel, abs(away - radius)));
    }
    else
        color = mix(color, vec3(0.95, 0.97, 0.90), 0.85 * outline(at, param[3].xy, max(0.035, hair), hair));
    return hazy(screen(color), deep);
}
"""
