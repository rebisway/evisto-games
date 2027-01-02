"""Colour, relief and gloss of each material, in the order of geometry.py."""

CODE = """
struct Surface { vec3 base; vec3 normal; float gloss; float sun; float metal; };     // sun: 1 unless its own relief hides it

// Tilts the normal of a face by the relief of a texture, seen in the frame of its uv
vec3 raised(vec3 n, float here, float right, float up, float depth)
{
    vec3 t = abs(n.y) > 0.7 ? vec3(1.0, 0.0, 0.0) : normalize(vec3(n.z, 0.0, -n.x));
    vec3 b = abs(n.y) > 0.7 ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
    return normalize(n - (t * (right - here) + b * (up - here)) * depth);
}
const float SETTS = 1.8;        // metres covered by the tile of the cobbles
const float DEPTH = 0.022;      // metres from the top of a sett to the bottom of its joint

// Place of the tile really seen along `view`: the ray is marched down into the relief (parallax occlusion)
vec2 sunk(vec2 q, vec3 view, vec2 dx, vec2 dy, float depth)
{
    const int STEPS = 24;
    vec2 step_ = -view.xz / max(view.y, 0.18) * depth / SETTS / float(STEPS);
    float level = 1.0, before = 1.0;
    float height = textureGrad(image0, q, dx, dy).a;
    for (int i = 0; i < STEPS && height < level; i++) {
        before = level - height;
        level -= 1.0 / float(STEPS);
        q += step_;
        height = textureGrad(image0, q, dx, dy).a;
    }
    // Between the last two steps, where the ray crosses the stone
    float after = height - level;
    return q - step_ * after / max(after + before, 0.001);
}
// Part of the sun left by the neighbouring setts
float shaded(vec2 q, vec3 sun, vec2 dx, vec2 dy, float depth)
{
    const int STEPS = 8;
    float start = textureGrad(image0, q, dx, dy).a, hidden = 0.0;
    vec2 step_ = sun.xz / sun.y * depth / SETTS * (1.0 - start) / float(STEPS);
    for (int i = 1; i <= STEPS; i++) {
        float ray = start + (1.0 - start) * float(i) / float(STEPS);
        hidden = max(hidden, textureGrad(image0, q + step_ * float(i), dx, dy).a - ray);
    }
    return 1.0 - clamp(hidden * 2.5, 0.0, 0.5);
}
// `color` with `share` of its hue removed
vec3 greyed(vec3 color, float share)
{
    return mix(color, vec3(dot(color, vec3(0.30, 0.59, 0.11))), share);
}
Surface surface(int material, vec2 uv, vec3 base, vec3 n, float fine, vec3 position)
{
    Surface s = Surface(base, n, 0.0, 1.0, 0.0);
    const float STEP = 0.012;
    if (material == 1) {                        // cobbles
        vec2 q = uv / SETTS, d = vec2(STEP / SETTS, 0.0), dx = dFdx(q), dy = dFdy(q);
        float depth = DEPTH * fine;
        bool ground = n.y > 0.9 && param[3].yzw != vec3(0.0) && depth > 0.0;
        if (ground)
            q = sunk(q, normalize(param[3].yzw - position), dx, dy, depth);
        vec4 t = textureGrad(image0, q, dx, dy);
        s.base = greyed(t.rgb * mix(vec3(1.0), base * 2.2, 0.35), 0.72) * vec3(0.90, 0.92, 0.96);
        if (fine > 0.0)
            s.normal = raised(n, t.a, textureGrad(image0, q + d.xy, dx, dy).a,
                              textureGrad(image0, q + d.yx, dx, dy).a, 1.8 * fine);
        // The joints lie in the shade of the stones around them
        s.base *= mix(1.0, 0.62 + 0.38 * smoothstep(0.1, 0.75, t.a), fine);
        if (ground)
            s.sun = shaded(q, param[0].xyz, dx, dy, depth);
        s.gloss = 0.2 * smoothstep(0.6, 0.95, t.a);
    } else if (material == 2) {                 // brick: a tile of 1.9 m
        vec2 q = vec2(uv.x, -uv.y) / 1.9;
        vec4 t = texture(image1, q);
        s.base = greyed(t.rgb * mix(vec3(1.0), base * 1.9, 0.45), 0.25);
        if (fine > 0.0)
            s.normal = raised(n, t.a, texture(image1, q + vec2(STEP / 1.9, 0)).a,
                              texture(image1, q - vec2(0, STEP / 1.9)).a, 1.3 * fine);
    } else if (material == 3 || material == 14 || material == 4 || material == 7 || material == 5) {
        vec2 quarter = material == 4 ? vec2(1, 0) : material == 5 ? vec2(0, 1) : material == 7 ? vec2(1, 1) : vec2(0, 0);
        float size = material == 4 ? 1.0 : material == 5 ? 1.2 : material == 14 ? 2.4 : material == 7 ? 2.0 : 1.8;
        vec2 q = vec2(uv.x, -uv.y) / size;
        vec4 t = atlas(quarter, q);
        if (material == 5)
            s.base = base * (t.rgb * 1.5);
        else
            s.base = t.rgb * mix(vec3(1.0), base * (material == 4 ? 1.9 : 1.5), 0.6);
        if (material == 4)                      // dark wood is dull, as that of the sleepers
            s.base = greyed(s.base, 0.65 * (1.0 - smoothstep(0.17, 0.35, dot(base, vec3(0.30, 0.59, 0.11)))));
        if (fine > 0.0)
            s.normal = raised(n, t.a, atlas(quarter, q + vec2(STEP / size, 0)).a,
                              atlas(quarter, q - vec2(0, STEP / size)).a, 0.9 * fine);
        s.gloss = material == 5 ? 0.35 + 0.4 * smoothstep(0.75, 1.0, t.a) : material == 4 ? 0.1 : 0.06;
    } else if (material == 6) {                 // polished brass and copper
        s.base = base * (0.92 + 0.16 * grain(uv * 9.0));
        s.metal = 1.0;
    } else if (material == 10) {                // envelope of the airship
        float seam = 1.0 - smoothstep(0.01, 0.03, abs(fract(uv.y / 1.1) - 0.5) * 1.1);
        s.base = mix(base * (0.88 + 0.24 * grain(uv * 2.5)), vec3(0.42, 0.27, 0.13), seam);
        s.gloss = 0.15;
    } else if (material == 12) {                // foliage
        s.base = base * (0.6 + 0.9 * grain(position.xz * 5.0 + position.y * 3.0));
    } else if (material == 13) {                // rail steel: rusty web, polished head
        s.base = mix(base * (0.8 + 0.4 * grain(uv * 12.0)), vec3(0.46, 0.43, 0.40), step(0.9, n.y));
        s.gloss = 0.35 * step(0.9, n.y);
    }
    return s;
}
"""
