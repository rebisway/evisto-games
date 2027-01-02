"""The sky dome, painted by the panorama of tools/panorama.py: same elevations."""

CODE = """
vec4 sky(vec3 position)
{
    vec3 way = normalize(position);
    vec2 at = vec2(atan(way.z, way.x) / 6.2831853 + 0.5, (0.75 - way.y) / 0.85);
    vec3 color = textureLod(image3, vec2(at.x, clamp(at.y, 0.002, 0.998)), 0.0).rgb;
    return vec4(color, 1.0);
}
"""
