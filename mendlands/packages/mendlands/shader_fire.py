"""Shader of the fire: a volume of hot gas followed along the ray of each pixel, drawn on a pane turned to the eye."""

PANE = 1.15             # metres, half size of the pane
MIDDLE = .75            # metres of its middle above the ground
FIRE = """
// Noise of the picture, without the finer sizes
float gas(vec2 p)
{
    return textureLod(image0, (fract(p / CELLS) * CELLS * TEXELS + GUARD) / (CELLS * TEXELS + 2.0 * GUARD), 1.0).r - 0.5;
}
// Heat at a point, in metres from the foot: below 0 out of the flames
float heat(vec3 q, float time)
{
    float high = q.y / 1.35;
    // eddies which rise faster than the flames and push them aside, more and more
    vec2 push = vec2(gas(vec2(1.5 * q.x + 0.6 * q.z, 1.5 * q.y - 1.9 * time)), gas(vec2(1.5 * q.z - 0.6 * q.x + 11.0, 1.4 * q.y - 1.7 * time)));
    q.xz += push * 0.62 * (0.10 + high);
    float torn = gas(vec2(6.4 * q.x + 2.6 * q.z + 5.0, 1.5 * q.y - 3.0 * time)) + 0.8 * gas(vec2(6.9 * q.z - 3.4 * q.x + 21.0, 1.9 * q.y - 3.7 * time));
    torn += 0.55 * gas(vec2(13.0 * q.x - 7.0 * q.z, 4.2 * q.y - 6.5 * time));
    float wide = 0.36 * pow(clamp(1.08 - high, 0.0, 1.0), 0.70) * smoothstep(-0.25, 0.14, high) + 0.001;
    return 1.0 - length(q.xz) / wide + 3.1 * torn * (0.30 + 0.85 * high) - 0.10 - 0.22 * high;
}
// `from`: the point of the pane, from its middle; param[3].xyz: the eye, from the foot
vec4 fire(vec3 from, float deep)
{
    const int STEPS = 26;
    const float REACH = 0.62;
    vec3 eye = param[3].xyz, way = normalize(from + vec3(0.0, FIRE_MIDDLE, 0.0) - eye);
    float time = mod(param[0].w, 3600.0), step_ = 2.0 * REACH / float(STEPS);
    // the part of the ray around the axis of the fire
    float flat_ = max(dot(way.xz, way.xz), 0.08), near = -dot(eye.xz, way.xz) / flat_;
    if (way.y < -0.5)
        near = min(near, (0.35 - eye.y) / way.y);
    float along = max(near - REACH, 0.05) + step_ * hash(gl_FragCoord.xy);
    float clear = 1.0, thick = 0.0;
    for (int k = 0; k < STEPS; k++, along += step_)
    {
        vec3 q = eye + along * way;
        if (q.y < 0.0 || q.y > 1.6 || dot(q.xz, q.xz) > 0.5)
            continue;
        float hot = heat(q, time);
        if (hot <= 0.0)
            continue;
        hot = min(hot, 1.4);
        thick += step_ * hot * (1.25 - 0.5 * q.y);
        clear *= exp(-step_ * 20.0 * hot * smoothstep(0.0, 0.12, hot));
    }
    // red where the ray meets little of it, then orange, yellow, and nearly white in its heart
    vec3 color = mix(vec3(0.86, 0.20, 0.03), vec3(1.0, 0.47, 0.06), smoothstep(0.0, 0.07, thick));
    color = mix(color, vec3(1.0, 0.76, 0.22), smoothstep(0.08, 0.30, thick));
    color = mix(color, vec3(1.0, 0.95, 0.70), smoothstep(0.26, 0.60, thick));
    float full = 1.0 - clear;
    vec3 sum = full * color;
    // sparks
    for (int k = 0; k < 9; k++)
    {
        float n = float(k), rise = fract(0.42 * time + 0.381 * n), turn = 2.4 * n + floor(0.42 * time + 0.381 * n);
        vec3 spark = vec3(0.10 * sin(turn) + 0.26 * rise * sin(4.0 * rise + turn), 0.30 + 1.45 * rise, 0.10 * cos(turn) + 0.26 * rise * cos(5.0 * rise + 1.7 * turn)) - eye;
        float glow = (1.0 - rise) * exp(-pow(length(cross(spark, way)) / 0.0065, 2.0));
        sum += (1.0 - full) * glow * vec3(1.0, 0.62, 0.22);
        full += (1.0 - full) * glow;
    }
    if (full < 0.004)
        discard;
    return vec4(hazy(vec4(sum / full, 1.0), deep).rgb, full);
}
"""


def fire():
    return FIRE.replace("FIRE_MIDDLE", str(MIDDLE))
