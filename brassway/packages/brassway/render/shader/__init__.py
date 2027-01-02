"""Shader of the scene: textured materials under a low evening sun.

`position` and `normal` are those of the mesh: world space for the static district, own frame for moving parts.
param[3].x holds the material, param[3].yzw the eye for the level of detail.
"""
from . import common, glow, halo, lamps, lighting, metal, occlusion, sky, surfaces

SUN = (0.22, 0.76, -0.61)       # direction towards the sun
# Read by the shader as image0 to image3, made by tools/make_textures.py
IMAGES = ("assets/cobbles.png", "assets/brick.png", "assets/surfaces.png", "assets/panorama.png")

_MAIN = """
// Colour of the material itself, before the air in front of it
vec4 material_color(vec3 position, vec3 normal, vec2 uv, bool fixed_part)
{
    int material = int(param[3].x + 0.5);
    vec3 n = normalize(normal);
    if (material == 11)
        return sky(position);
    vec4 shining = glowing(material, uv, param[1].rgb, n);
    if (shining.a >= 0.0)
        return shining;
    // Patterns lose their relief with distance; the mipmaps do the rest
    float away_eye = fixed_part ? distance(position, param[3].yzw) : 0.0;
    float fine = 1.0 - smoothstep(18.0, 45.0, away_eye);
    return vec4(lit_surface(surface(material, uv, param[1].rgb, n, fine, position), position, away_eye, fixed_part), 1.0);
}

vec4 shade(vec3 position, vec3 normal, vec2 uv)
{
    // Only the static district is given the eye, and only its positions are in the world
    bool fixed_part = param[3].yzw != vec3(0.0);
    vec4 color = material_color(position, normal, uv, fixed_part);
    if (fixed_part && int(param[3].x + 0.5) != 16)
        color.rgb += halos(param[3].yzw, position);
    return color;
}
"""

SHADER = (common.CODE + sky.CODE + surfaces.CODE + glow.CODE + lamps.CODE + occlusion.CODE + metal.CODE
          + lighting.CODE
          + halo.CODE + _MAIN)
