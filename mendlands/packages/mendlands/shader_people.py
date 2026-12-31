"""Shader of the inhabitants: one mesh each, bent at its joints. The angles come three by three in the numbers of `params`, eight bits each."""
from .models_body import APART, HIP, HIPS, JOINT, NECK, SHOULDER, SHOULDERS, THIGH, UPPER_ARM

KIND = 0x48                 # first byte of the colour of a body; the two others are its heading
REACH = 2.2                 # radians, the largest angle

BONES = f"""
const float HIP_ = {HIP}, NECK_ = {NECK}, SHOULDER_ = {SHOULDER}, HIPS_ = {HIPS}, SHOULDERS_ = {SHOULDERS}, THIGH_ = {THIGH}, UPPER_ARM_ = {UPPER_ARM}, JOINT_ = {JOINT}, APART_ = {float(APART)};
vec3 unpacked(float v)
{{
    v = floor(v + 0.5);
    return vec3(mod(v, 256.0), mod(floor(v / 256.0), 256.0), floor(v / 65536.0));
}}
vec3 angles(float v)
{{
    return (unpacked(v) / 255.0 * 2.0 - 1.0) * {REACH};
}}
// Turn around the axis x, forwards below 0
vec3 pitched(vec3 v, float a)
{{
    float s = sin(a), c = cos(a);
    return vec3(v.x, v.y * c - v.z * s, v.y * s + v.z * c);
}}
vec3 headed(vec3 v, float lying)
{{
    if (lying > 0.5)
        v = vec3(v.x, v.z, -v.y);
    float a = 6.2831853 * (floor(param[1].y * 255.0 + 0.5) * 256.0 + floor(param[1].z * 255.0 + 0.5)) / 65536.0, s = sin(a), c = cos(a);
    return vec3(v.x * c + v.z * s, v.y, v.z * c - v.x * s);
}}
"""

MOVE = """
// A point of somebody who stands, in the pose of what they do; `at` is under the hips
vec3 bent(vec3 position, vec2 uv, vec3 at)
{
    vec3 one = angles(param[3].x), two = angles(param[3].y), three = angles(param[3].z), last = unpacked(param[3].w);
    float bone = floor(uv.y / APART_), back = three.z, nod = (last.x / 255.0 * 2.0 - 1.0) * REACH_;
    bool right = mod(bone, 2.0) > 0.5;
    vec3 p = position - at - vec3(0.0, HIP_, 0.0);
    if (bone < 0.5)
        p = pitched(p, back * smoothstep(-0.09, 0.12, p.y));
    else if (bone < 1.5)
        p = pitched(vec3(0.0, NECK_, 0.0), back) + pitched(p - vec3(0.0, NECK_, 0.0), back + nod);
    else if (bone < 5.5)
    {
        float thigh = right ? one.y : one.x, knee = right ? two.x : one.z;
        p.y += JOINT_;
        vec3 low = p + vec3(0.0, THIGH_, 0.0);
        p = pitched(low, knee * smoothstep(0.075, -0.075, low.y)) - vec3(0.0, THIGH_, 0.0);
        p = pitched(p, thigh * smoothstep(0.10, -0.08, low.y - THIGH_));
        p.y -= JOINT_;
    }
    else
    {
        float arm = right ? two.z : two.y, elbow = right ? three.y : three.x;
        vec3 joint = vec3(right ? SHOULDERS_ : -SHOULDERS_, SHOULDER_, 0.0);
        p -= joint;
        vec3 low = p + vec3(0.0, UPPER_ARM_, 0.0);
        float high = low.y - UPPER_ARM_;
        p = pitched(low, elbow * smoothstep(0.065, -0.065, low.y)) - vec3(0.0, UPPER_ARM_, 0.0);
        p = pitched(p, mix(back, 0.3 * back + arm, smoothstep(0.065, -0.05, high))) + pitched(joint, back);
    }
    return at + vec3(0.0, HIP_, 0.0) + headed(p, last.z);
}
""".replace("REACH_", str(REACH))

SHADE = """
// The normal follows the bone of its triangle; the uv and `what` become those of a thing, see shader.py
void turned_(inout vec3 n, inout vec2 uv, out vec4 what)
{
    vec3 one = angles(param[3].x), two = angles(param[3].y), three = angles(param[3].z), last = unpacked(param[3].w);
    float bone = floor(uv.y / APART_), back = three.z, a = back;
    bool right = mod(bone, 2.0) > 0.5;
    if (bone > 0.5 && bone < 1.5)
        a = back + (last.x / 255.0 * 2.0 - 1.0) * REACH_;
    else if (bone > 1.5 && bone < 5.5)
        a = (right ? one.y : one.x) + (bone > 3.5 ? (right ? two.x : one.z) : 0.0);
    else if (bone > 5.5)
        a = 0.3 * back + (right ? two.z : two.y) + (bone > 7.5 ? (right ? three.y : three.x) : 0.0);
    n = headed(pitched(n, a), last.z);
    uv.y -= APART_ * bone;
    what = vec4(last.y / 255.0, 0.0, 0.0, 0.0);
}
""".replace("REACH_", str(REACH))


def packed(*values):
    """Three angles as one number."""
    a, b, c = (min(255, max(0, round(255 * (v / REACH + 1) / 2))) for v in values)
    return float(a + 256 * b + 65536 * c)


def parameters(pose, light, lying):
    """`params` of the draw of somebody in a pose, see people.py."""
    head = min(255, max(0, round(255 * (pose.head / REACH + 1) / 2)))
    return (packed(*pose.thighs, pose.knees[0]), packed(pose.knees[1], *pose.arms), packed(*pose.elbows, pose.back),
            float(head + 256 * min(255, max(0, round(255 * light))) + 65536 * lying))


def color(heading):
    """`color` of the same draw."""
    turn = round(heading / 6.283185307179586 * 65536) % 65536
    return f"#{KIND:02X}{turn >> 8:02X}{turn & 255:02X}"
