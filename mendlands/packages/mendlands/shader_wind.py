"""Shader of the vertices: the wind in what grows, see shader.py for the kinds, and the pose of the inhabitants, see shader_people.py.
param[3].z of a plant: 0 still, 1 a tree, 2 low."""
from .shader_animals import ANIMAL_BONES
from .shader_people import BONES, MOVE

WIND = BONES + MOVE + ANIMAL_BONES + """
const vec2 WAY = vec2(0.8, 0.6);
vec3 move(vec3 position, vec3 normal, vec2 uv, vec3 at)
{
    float kind = param[1].x, high = position.y - at.y;
    if (kind > 0.27 && kind < 0.29)
        return bent(position, uv, at);
    if (kind > 0.29 && kind < 0.30)
        return animal_(position, normal, at);
    bool plant = kind > 0.6 && kind < 0.7, tuft = kind > 0.7 && kind < 0.8;
    if (high <= 0.0 || !(tuft || plant && param[3].z > 0.0))
        return position;
    float time = param[0].w, along = dot(WAY, at.xz), turn = 1.7 * at.x + at.z;
    vec3 way = vec3(WAY.x, 0.0, WAY.y);
    if (tuft || param[3].z > 1.5)
    {
        // waves run over the meadow, and every clump trembles at its own pace
        float wave = 0.5 + 0.5 * sin(1.5 * time - 0.45 * along + 0.6 * sin(0.21 * turn));
        float bend = (0.10 + 0.42 * wave * wave + 0.10 * sin(4.3 * time + turn)) * high * min(high, 0.6);
        return position + way * bend - vec3(0.0, 0.5 * bend * bend / high, 0.0);
    }
    // the trunk leans, the branches rock, the leaves flutter
    float gust = 0.55 + 0.45 * sin(0.5 * time - 0.06 * along);
    float lean = 0.016 * gust * (0.4 + 0.6 * sin((1.5 + 0.4 * sin(turn)) * time + turn)) * high * min(high / 4.0, 1.0);
    position += way * lean;
    if (uv.x < 4.0 || uv.x >= 17.0 && uv.x < 22.0)
    {
        position += vec3(0.5, 0.7, 0.4) * 0.035 * gust * min(high / 3.0, 1.0) * sin(2.1 * time + dot(position, vec3(0.9, 0.7, 0.8)));
        position += normal * 0.010 * gust * min(high, 1.0) * sin(7.0 * time + dot(position, vec3(5.1, 6.3, 4.7)));
    }
    return position;
}
"""
