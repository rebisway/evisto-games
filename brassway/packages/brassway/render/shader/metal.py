"""Polished brass and copper: they mirror the evening around them and catch the sun and the lanterns."""

CODE = """
// What a polished surface sees along `r`: dark warm ground, bright horizon, evening sky
vec3 surroundings(vec3 r)
{
    vec3 ground = vec3(0.07, 0.045, 0.03), horizon = vec3(1.15, 0.86, 0.54);
    if (r.y < 0.0)
        return mix(horizon * 0.6, ground, smoothstep(0.0, 0.35, -r.y));
    vec2 at = vec2(atan(r.z, r.x) / 6.2831853 + 0.5, (0.75 - r.y) / 0.85);
    vec3 above = textureLod(image3, vec2(at.x, clamp(at.y, 0.002, 0.998)), 1.0).rgb * 1.05;
    // A bright band and a darker one keep the curves readable
    return mix(horizon, above, smoothstep(0.0, 0.4, r.y)) + vec3(1.05, 0.80, 0.42) * exp(-70.0 * (r.y - 0.55) * (r.y - 0.55));
}

// `v` points to the eye
vec3 polished(vec3 tint, vec3 n, vec3 v, vec3 sun, float shadow, vec3 position, bool fixed_part)
{
    vec3 r = reflect(-v, n);
    float facing = max(dot(n, v), 0.0);
    vec3 mirror = pow(tint, vec3(1.15)) * 1.95;       // deeper than the paint of the same name
    mirror = mix(mirror, vec3(1.0, 0.82, 0.50), 0.6 * pow(1.0 - facing, 5.0));    // paler at grazing angles
    vec3 color = mirror * surroundings(r) + mirror * 0.14;
    float toward = max(dot(r, sun), 0.0);
    color += vec3(1.0, 0.84, 0.52) * (4.0 * pow(toward, 120.0) + 0.35 * pow(toward, 12.0)) * (0.25 + 0.75 * shadow);
    for (int i = 0; fixed_part && i < LAMPS; i++) {
        vec3 way = LAMP_AT[i] - position;
        float away = dot(way, way);
        if (away < 20.0)
            color += mirror * vec3(1.0, 0.64, 0.28) * pow(max(dot(r, way * inversesqrt(away)), 0.0), 30.0)
                     * 3.0 * (1.0 - away / 20.0);
    }
    // Too bright a highlight pales as a whole: clipping red alone would turn the gold green
    float top = max(color.r, max(color.g, color.b));
    if (top > 1.0)
        color = mix(color / top, vec3(1.0, 0.95, 0.76), smoothstep(1.0, 2.5, top));
    return color;
}
"""
