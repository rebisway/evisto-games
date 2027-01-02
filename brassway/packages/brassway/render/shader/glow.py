"""What shines by itself or lets light through: windows, lamps, glass and steam."""

CODE = """
// alpha < 0: not one of these materials
vec4 glowing(int material, vec2 uv, vec3 base, vec3 n)
{
    if (material == 16)                         // steam
        return vec4(vec3(0.93, 0.89, 0.84) * (0.82 + 0.18 * n.y), param[1].a);
    if (material == 9)                          // lamp glass
        return vec4(mix(base, vec3(1.0, 0.95, 0.8), 0.35), 1.0);
    if (material == 8) {                        // lit window behind its mullions
        vec2 pane = abs(fract(uv / vec2(0.32, 0.42)) - 0.5) * vec2(0.32, 0.42);
        if (pane.x > 0.135 || pane.y > 0.188)
            return vec4(0.10, 0.11, 0.11, 1.0);
        float warm = noise(floor(uv / vec2(0.32, 0.42)) * 0.73) * 0.5 + 0.5 * noise(uv * 0.8);
        vec3 room = mix(vec3(0.38, 0.22, 0.11), vec3(1.0, 0.72, 0.34), warm);
        return vec4(mix(room, vec3(0.62, 0.70, 0.82), 0.25 * noise(uv * 2.3)), 1.0);     // the sky in the glass
    }
    if (material == 15) {                       // glass roof
        vec2 pane = abs(fract(uv / vec2(0.75, 0.9)) - 0.5) * vec2(0.75, 0.9);
        if (pane.x > 0.35 || pane.y > 0.425)
            return vec4(0.13, 0.15, 0.16, 1.0);
        return vec4(mix(base, vec3(1.0, 0.86, 0.66), 0.4 * noise(uv * 1.7)), param[1].a);
    }
    return vec4(0.0, 0.0, 0.0, -1.0);
}
"""
