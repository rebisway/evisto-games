"""Light scattered by the evening air around each lantern."""

CODE = """
// Glow gathered along the sight line from the eye to `position`: a lantern hidden behind it adds nothing
vec3 halos(vec3 eye, vec3 position)
{
    vec3 ray = position - eye;
    float len = length(ray), glow = 0.0;
    ray /= max(len, 0.001);
    for (int i = 0; i < LAMPS; i++) {
        vec3 lamp = LAMP_AT[i] - eye;
        vec3 off = lamp - ray * clamp(dot(lamp, ray), 0.0, len);
        float d2 = dot(off, off);
        if (d2 < 2.5)
            glow += (0.70 * exp(-d2 * 12.0) + 0.24 / (1.0 + 6.0 * d2)) * (1.0 - d2 / 2.5)
                    * (1.0 - smoothstep(25.0, 55.0, length(lamp)));
    }
    return vec3(1.0, 0.66, 0.28) * glow;
}
"""
