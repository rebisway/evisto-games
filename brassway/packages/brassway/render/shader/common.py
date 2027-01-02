"""Noise and texture reading shared by the shader."""

CODE = """
float hash(vec2 p)
{
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
float noise(vec2 p)
{
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float grain(vec2 p)
{
    return 0.65 * noise(p) + 0.35 * noise(p * 3.1 + 7.0);
}
// One of the four surfaces of the atlas: colour and relief; q repeats inside its quarter
vec4 atlas(vec2 quarter, vec2 q)
{
    vec2 inside = 0.004 + fract(q) * 0.992;
    return textureGrad(image2, (quarter + inside) * 0.5, dFdx(q) * 0.5, dFdy(q) * 0.5);
}
"""
