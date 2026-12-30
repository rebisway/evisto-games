"""Shader of the scene: ground, rock, sky and things, with the light of the sun and the haze."""

# param[1].x: 0 relief, up to 0.125 shadow on the ground, see shadows.py, 0.2 fire, see shader_fire.py, 0.25 things of the game, 0.5 stones, 0.75 tufts, 1 sky
# param[1].z of the relief: altitude of the pond, see render.py, 0 without water
# param[1].y of the relief: radius of the brush, 25.5 m for 1; its centre then takes the place of the cell under the pointer
# param[3] of the things: x light of the sun, y -1 for a layer on the ground, or mark, from 0 to 1, 2 bright without light, 3 and more colour of an inhabitant
# param[3] of the stones and tufts: x light of the sun
# The picture of the noise: cells along its side, texels along a cell, and texels repeated around it for the smaller sizes
CELLS, TEXELS, GUARD = 30, 32, 32
SHADER = """
const float CELLS = %d.0, TEXELS = %d.0, GUARD = %d.0;
const vec3 SUN = vec3(%f, %f, %f);
const float SIZE = %f, CELL = %f;
const int OCTAVES = %d;
const bool CLOSE = %s, CAST = %s;
const int PAINT_COUNT = %d;
const vec4 PAINTS[PAINT_COUNT] = vec4[PAINT_COUNT](%s);
const vec3 SKY = vec3(0.700, 0.775, 0.830);
const vec3 SUNLIGHT = vec3(1.56, 1.34, 1.02), SKYLIGHT = vec3(0.27, 0.34, 0.45);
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
        kept = textureLod(image0, (fract(p / CELLS) * CELLS * TEXELS + GUARD) / (CELLS * TEXELS + 2.0 * GUARD), max(0.0, log2(size * TEXELS))).r;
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
               + SKYLIGHT * sky * sky * (0.62 + 0.38 * n.y) + vec3(0.11, 0.095, 0.075) * (1.0 - sky);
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
    return vec4(mix(color.rgb, SKY, 0.97 * (1.0 - exp(-max(deep - 50.0, 0.0) / 1300.0))), 1.0);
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
vec4 thing(vec3 position, vec3 n, vec2 uv, float deep)
{
    if (param[3].y > 2.5)
        return vec4(param[3].y < 3.5 ? vec3(0.96, 0.62, 0.28) : param[3].y < 4.5 ? vec3(0.42, 0.72, 0.86) : vec3(0.70, 0.82, 0.42), 1.0);
    vec4 paint = PAINTS[clamp(int(uv.x), 0, PAINT_COUNT - 1)];
    if (param[3].y < -0.5)
        return layer(position, n, paint.rgb, (fract(uv.x) - 0.02) / 0.96, uv.y, deep);
    if (param[3].y > 1.5)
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
    color = mix(color, vec3(1.0, 0.62, 0.16), param[3].y);
    float sun = param[3].x * cast_();
    vec3 shown = lit(color, n, sun, 0.66 + 0.34 * n.y);
    // shine of the sun, the eye being taken as far away
    vec3 ahead = normalize(vec3(param[4].w, param[5].w, param[6].w));
    shown += vec3(1.0, 0.94, 0.82) * gloss * 0.45 * sun * pow(max(dot(n, normalize(SUN - ahead)), 0.0), sharp);
    return hazy(screen(shown), deep);
}
// NATURE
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
        vec3 blue = heaven(way, length(fwidth(way.xz / (max(way.y, 0.0) + 0.12))));
        float near = max(dot(way, SUN), 0.0);
        return vec4(blue + vec3(1.0, 0.90, 0.70) * (0.12 * pow(near, 8.0) + 0.35 * pow(near, 180.0)), 1.0);
    }
    if (kind > 0.6 && kind < 0.7)
        return plant(position, n, uv, deep);
    if (kind > 0.4 && kind < 0.47)
        return water(position, uv, deep);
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
        return thing(position, n, uv, deep);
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
    float strewn = CLOSE && pixel < 0.14 ? smoothstep(0.35, 0.60, fine) * (1.0 - 0.75 * top) * (1.0 - steep) * (1.0 - smoothstep(0.1, 0.4, alive)) : 0.0;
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
    rock *= strata;
    rock = mix(rock, vec3(0.56, 0.44, 0.33), 0.40 * smoothstep(0.55, 0.75, clefts) * smoothstep(0.40, 0.65, broad));

    // pale dust and pebbles on the benches, damp clay at the bottom
    float mottled = 0.6 * fine + 0.4 * broad;
    vec3 dust = mix(vec3(0.54, 0.50, 0.44), vec3(0.72, 0.68, 0.61), smoothstep(0.25, 0.75, 0.75 * mottled + 0.25 * grit));
    vec3 clay = mix(vec3(0.30, 0.27, 0.23), vec3(0.44, 0.39, 0.33), 0.6 * fine + 0.4 * grit);
    // desert: dry earth in patches, its crust cracked, sand blown over it
    vec3 grass = mix(vec3(0.57, 0.46, 0.34), vec3(0.72, 0.61, 0.46), smoothstep(0.2, 0.8, 0.55 * mottled + 0.45 * grit));
    float crust = smoothstep(0.42, 0.58, layers(place * 0.23 + 60.0, pixel * 0.23));
    float crack = (1.0 - smoothstep(0.0, 0.045, abs(layers(place * 1.7 + 80.0, pixel * 1.7) - 0.5))) * crust * (1.0 - smoothstep(0.03, 0.20, pixel));
    grass = mix(grass, vec3(0.78, 0.69, 0.54), 0.55 * (1.0 - crust)) * (1.0 - 0.30 * crack);
    // living meadow, then the mud of the shore
    float lush = smoothstep(0.15, 0.60, alive + 0.5 * (fine - 0.5));
    vec3 meadow = mix(vec3(0.24, 0.31, 0.14), vec3(0.45, 0.49, 0.25), smoothstep(0.2, 0.8, 0.4 * grit + 0.3 * fine + 0.3 * broad));
    meadow *= mix(0.66, 1.0, smoothstep(0.010, 0.05, pixel));       // the blades are drawn near the eye
    grass = mix(grass, meadow, lush);
    dust *= mix(vec3(1.0), strata, 0.55);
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
        float bump = mix(0.045 * grit + 0.05 * stones.x, 0.42 * rough + 0.20 * clefts - 0.06 * joint - 0.03 * cleft, steep);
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
