"""Low evening sun, sky light, lanterns and haze."""

CODE = """
vec3 lit_surface(Surface s, vec3 position, float away_eye, bool fixed_part)
{
    vec3 sun = param[0].xyz, n = s.normal, glow = vec3(0.0);
    float shadow = sunlight() * s.sun;
    vec3 light = max(dot(n, sun), 0.0) * shadow * vec3(1.50, 1.20, 0.86)
               + mix(vec3(0.46, 0.38, 0.31), vec3(0.52, 0.56, 0.70), 0.5 + 0.5 * n.y);
    // Soot and shade gather at the foot of the walls
    if (abs(n.y) < 0.5)
        light *= 0.70 + 0.30 * smoothstep(0.0, 1.4, position.y);
    // Recesses, and the warm work lights of the factory hall; moving parts are in their own frame
    if (fixed_part) {
        light *= mix(0.38, 1.0, openness(position, n));
        if (position.x > 6.4 && position.x < 12.1 && position.z > 8.0 && position.z < 30.0 && position.y < 6.5)
            light += vec3(0.30, 0.22, 0.13) * (0.6 + 0.4 * max(-n.x, n.y));
    }
    for (int i = 0; away_eye < 55.0 && i < LAMPS; i++) {
        vec3 way = LAMP_AT[i] - position;
        float away = dot(way, way);
        if (away < 16.0)
            glow += vec3(1.0, 0.62, 0.25) * max(dot(n, way) * inversesqrt(away), 0.0) * (1.0 - away / 16.0) / (1.0 + away);
    }
    vec3 color = s.base * (light + 1.6 * glow);
    if (s.metal > 0.0) {
        // Moving parts have no eye in their own frame: a fixed one stands for it
        vec3 v = fixed_part ? normalize(param[3].yzw - position) : normalize(vec3(0.3, 0.45, -0.85));
        float open_part = fixed_part ? mix(0.5, 1.0, openness(position, n)) : 1.0;
        color = polished(s.base, n, v, sun, shadow, position, fixed_part) * open_part;
    }
    // A sheen seen at grazing sun, without the place of the eye
    vec3 half_way = normalize(sun + vec3(0.0, 0.45, -0.9));
    color += s.gloss * pow(max(dot(n, half_way), 0.0), 24.0) * shadow * vec3(1.0, 0.82, 0.55);
    // Warm haze over what lies beyond the walls
    color = mix(color, vec3(0.86, 0.72, 0.62), 0.55 * smoothstep(13.0, 55.0, max(abs(position.x), position.z - 30.0)));
    // Soft shoulder, then a little more contrast
    color = color * (1.0 + 0.10 * color) / (1.0 + 0.24 * color);
    color = mix(color, color * color * (3.0 - 2.0 * color), 0.24);
    // Golden lights against slightly cool shadows
    float bright = dot(color, vec3(0.30, 0.59, 0.11));
    return color * mix(vec3(0.96, 0.98, 1.05), vec3(1.05, 1.01, 0.93), smoothstep(0.08, 0.75, bright));
}
"""
