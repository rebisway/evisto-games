"""Shader of the animals: one mesh each, whose legs, neck, tail and wings bend, and its coat. The place of a point at rest is found again from its uv (z, then y and
ten times its matter) and from the length of its normal (x), see animals_mesh.py. The pose is in `params`, eight bits each, as that of the people."""
from .animals_mesh import MATTER, MIDDLE, NUMBERS, TABLE, WIDE

KIND = 0x4B                 # first byte of the colour of an animal; the two others are its heading
COLUMNS = 5                 # of the sheet of the coats, see tools/animal_coats.py
MOST_SWING, MOST_BEND, LARGEST = .9, 2.1, 2.5          # radians of a leg and of a neck, and times its size, for 255
GAITS = WALK, HOP, FLY, SWIM, STILL = range(5)
# hairs in a metre, across; colour of the beak and claws of each bird
HAIRS = {"deer": 330., "stag": 260., "gazelle": 380., "goat": 210., "fox": 420., "lynx": 420., "jackal": 420., "genet": 560., "rabbit": 720., "hare": 680., "coypu": 480., "warthog": 130., "horse": 250., "wolf": 330., "marmot": 540.}
WET = "frog", "trout", "tilapia", "carp"        # skin or scales instead of feathers
BEAKS = {"thrush": (.62, .46, .24), "jay": (.10, .09, .10), "kingfisher": (.09, .08, .08), "weaver": (.10, .09, .09), "hoopoe": (.20, .16, .15), "stork": (.72, .20, .10)}


def bones():
    """The joints of each animal, its hairs and the colour of its beak, as a choice: some cards take minutes to prepare a large table."""
    made = []
    for n, one in enumerate(TABLE):
        b, kind = one["bones"], one["name"].removesuffix("_fly")
        rows = (*b["front"], *b["hind"]), (*b["knee"], *b["hock"]), (b["belly"], *b["neck"], b["reach"]), (*b["tail"], *one["span"]), (*BEAKS.get(kind, (.13, .11, .10)), -1. if kind in WET else HAIRS.get(kind, 0.))
        made.append(f"case {n}: " + " ".join(f"{name} = vec4(%.4f, %.4f, %.4f, %.4f);" % row for name, row in zip(("joints", "low", "neck", "tail", "more"), rows)) + " break;")
    return "\n".join(made)


ROWS = -(-len(TABLE) // COLUMNS)
FRAMES = f"""
void frame_(int which, out vec4 joints, out vec4 low, out vec4 neck, out vec4 tail, out vec4 more)
{{
    joints = low = neck = tail = more = vec4(0.0);
    switch (which)
    {{
{bones()}
    }}
}}
vec2 turned2(vec2 v, float a)       // (y, z) around x: what is under goes back, what is ahead goes down
{{
    float s = sin(a), c = cos(a);
    return vec2(v.x * c - v.y * s, v.x * s + v.y * c);
}}
"""
ANIMAL_BONES = FRAMES + f"""
// The pose of a point at rest; its size and its heading come after
vec3 posed(vec3 p, out float size)
{{
    vec3 one = unpacked(param[3].x), two = (unpacked(param[3].y) / 255.0 * 2.0 - 1.0) * {MOST_BEND}, three = (unpacked(param[3].z) / 255.0 * 2.0 - 1.0) * {MOST_BEND}, last = unpacked(param[3].w);
    size = last.y / 255.0 * {LARGEST};
    vec4 joints, low, neck, tail, more;
    frame_(int(last.x + 0.5), joints, low, neck, tail, more);
    float turn = one.x / 255.0 * 6.2831853, most = one.y / 255.0 * {MOST_SWING}, side = p.x < 0.0 ? -1.0 : 1.0;
    int gait = int(one.z + 0.5);
    if (gait < 2 && p.y < neck.x * 1.08)
    {{
        bool fore = p.z > 0.5 * (joints.y + joints.w);
        vec2 top = fore ? joints.xy : joints.zw, knee = fore ? low.xy : low.zw;
        float away = gait == 1 ? (fore ? 0.0 : 2.2) : fore ? (side > 0.0 ? 0.0 : 3.1416) : (side > 0.0 ? 3.77 : 0.63);
        float swing = -most * sin(turn + away), fold = 1.5 * most * max(0.0, cos(turn + away)) * (fore ? 1.0 : 0.7);
        float a = fold * smoothstep(knee.x + 0.05 * neck.x, knee.x - 0.05 * neck.x, p.y);
        p.yz = knee + turned2(p.yz - knee, a);
        a = swing * smoothstep(1.08, 0.66, p.y / neck.x);
        p.yz = top + turned2(p.yz - top, a);
    }}
    float ahead = 0.72 * (p.z - neck.z) + 0.60 * (p.y - neck.y), bent = smoothstep(-0.25, 1.0, ahead / neck.w) * step(neck.x, p.y);
    if (bent > 0.0)
    {{
        float a = two.x * bent, b = two.y * bent, s = sin(b), c = cos(b);
        p.yz = neck.yz + turned2(p.yz - neck.yz, a);
        p.xz = vec2(0.0, neck.z) + vec2(p.x * c + (p.z - neck.z) * s, (p.z - neck.z) * c - p.x * s);
    }}
    float behind = tail.y - p.z;
    if (behind > 0.0 && gait != 2)
    {{
        float b = two.z * smoothstep(0.0, 0.25 * tail.w, behind), s = sin(b), c = cos(b);
        p.xz = vec2(p.x * c - behind * -s, tail.y - behind * c - p.x * s);
    }}
    if (gait == 2)                  // both wings, whose ends come late
    {{
        float out_ = abs(p.x), a = (three.y * smoothstep(0.018, 0.055, out_) + 0.55 * three.z * smoothstep(0.08, 0.17, out_)) * side, s = sin(a), c = cos(a);
        vec2 joint = vec2(0.022 * side, joints.x);
        p.xy = joint + vec2((p.x - joint.x) * c - (p.y - joint.y) * s, (p.x - joint.x) * s + (p.y - joint.y) * c);
    }}
    vec2 middle = vec2(max(neck.x, 0.0), 0.0);
    p.yz = middle + turned2(p.yz - middle, three.x);
    if (gait == 2 || gait == 3)     // leaning into a turn
    {{
        float a = gait == 2 ? two.z : 0.0, s = sin(a), c = cos(a);
        vec2 q = p.xy - vec2(0.0, tail.x);
        p.xy = vec2(0.0, tail.x) + vec2(q.x * c - q.y * s, q.x * s + q.y * c);
    }}
    return p;
}}
vec3 animal_(vec3 position, vec3 normal, vec3 at)
{{
    float size;
    vec3 p = posed(position - at, size);
    return at + headed(p * size, 0.0);
}}
"""

ANIMAL_SHADE = f"""
vec3 coat_(int which, vec2 at)
{{
    vec2 cell = vec2(float(which - which / {COLUMNS} * {COLUMNS}), float(which / {COLUMNS}));
    return texture(image2, (cell + at) / vec2({COLUMNS}.0, {ROWS}.0)).rgb;
}}
vec4 animal(vec3 position, vec3 normal, vec2 uv, float deep)
{{
    int matter = int(floor(uv.y / {MATTER} + 0.02)), which;
    vec3 rest = vec3((length(normal) - {MIDDLE}) / {WIDE}, uv.y - {MATTER} * float(matter), uv.x), still = normalize(normal), n = still;
    float sun = cast_(), pixel = length(fwidth(position));
    vec3 one = unpacked(param[3].x), two = (unpacked(param[3].y) / 255.0 * 2.0 - 1.0) * {MOST_BEND}, three = (unpacked(param[3].z) / 255.0 * 2.0 - 1.0) * {MOST_BEND}, last = unpacked(param[3].w);
    vec4 joints, low, frame, span, more;
    which = int(last.x + 0.5);
    frame_(which, joints, low, frame, span, more);
    float size = last.y / 255.0 * {LARGEST};
    // the turns of this place: forwards, aside, and around the way ahead, as in posed()
    bool flies = one.z > 1.5;
    float most = one.y / 255.0 * {MOST_SWING}, turn = one.x / 255.0 * 6.2831853, nods = three.x, looks = 0.0, rolls = flies ? two.z : 0.0;
    if (!flies)
    {{
        bool fore = rest.z > 0.5 * (joints.y + joints.w);
        float away = one.z > 0.5 ? (fore ? 0.0 : 2.2) : (fore ? 0.0 : 0.63) + (rest.x > 0.0 ? 0.0 : 3.1416), knee = fore ? low.x : low.z;
        nods += -most * sin(turn + away) * smoothstep(1.08, 0.66, rest.y / max(frame.x, 0.001)) + 1.5 * most * max(0.0, cos(turn + away)) * step(rest.y, knee);
    }}
    else
        rolls += (three.y * smoothstep(0.018, 0.055, abs(rest.x)) + 0.55 * three.z * smoothstep(0.08, 0.17, abs(rest.x))) * sign(rest.x);
    float bent = smoothstep(-0.25, 1.0, (0.72 * (rest.z - frame.z) + 0.60 * (rest.y - frame.y)) / frame.w) * step(frame.x, rest.y);
    nods += two.x * bent;
    looks += two.y * bent;
    n.yz = turned2(n.yz, nods);
    n.xz = vec2(n.x * cos(looks) + n.z * sin(looks), n.z * cos(looks) - n.x * sin(looks));
    n.xy = vec2(n.x * cos(rolls) - n.y * sin(rolls), n.x * sin(rolls) + n.y * cos(rolls));
    n = normalize(headed(n, 0.0));
    vec3 way = normalize(position - seeing());
    vec3 half_ = normalize(SUN - way);
    float shine = 0.0, sharp = 20.0, soft = 0.35, hairs = more.w;
    vec3 color;
    float z = clamp((rest.z - span.z) / span.w, 0.004, 0.996);
    vec3 side = coat_(which, vec2(z, 0.6667 * clamp(1.0 - rest.y / span.w, 0.004, 0.996))), top = coat_(which, vec2(z, 0.6667 + 0.3333 * clamp(2.0 * abs(rest.x) / span.w, 0.008, 0.99)));
    color = mix(side, top, smoothstep(0.55, 0.88, still.y) * step(frame.x, rest.y));
    if (matter == 0)
    {{
        bool leg = rest.y < frame.x;
        if (hairs > 0.0)
        {{
            // strands along the way the hair lies, backwards and down
            vec2 flank = leg ? vec2(rest.z, rest.y) : vec2(rest.y - 0.38 * rest.z, rest.z + 0.38 * rest.y), back = vec2(rest.x, rest.z);
            vec2 lie_ = abs(still.y) > 0.74 ? back : flank;
            vec2 strand = lie_ * vec2(hairs, 0.13 * hairs);
            strand.x += 1.6 * kept(lie_ * hairs * 0.10 + 3.0, pixel * hairs * 0.10 / size);
            float thin = kept(strand, pixel * hairs / size), tuft_ = kept(strand * vec2(0.34, 0.45) + 17.0, 0.34 * pixel * hairs / size), close = 1.0 - smoothstep(0.25, 1.6, pixel * hairs / size);
            float lock_ = 0.60 * thin + 0.40 * tuft_;
            color *= mix(1.0, 0.62 + 0.76 * lock_, 0.35 + 0.65 * close);
            n = bumped(position, n, size * (0.0011 * tuft_ + 0.0005 * thin) * 330.0 / hairs, close);
            shine = 0.10 * (0.4 + 0.9 * lock_);
            sharp = 14.0;
            soft = 0.55;
        }}
        else
        {{
            shine = hairs < 0.0 ? 0.55 : 0.16;        // wet skin and scales, then feathers
            sharp = hairs < 0.0 ? 60.0 : 24.0;
        }}
        // in the shade of the body: the belly, and the inside of the legs
        float under = 1.0 - 0.42 * smoothstep(0.25, -0.75, still.y) - (leg ? 0.25 * smoothstep(0.6, -0.4, still.x * sign(rest.x)) * smoothstep(0.55, 1.0, rest.y / max(frame.x, 0.01)) : 0.0);
        color *= under;
    }}
    else if (matter == 1)           // horn, in rings
    {{
        float ring = kept(vec2(rest.y * 170.0, 2.0 * atan(rest.x, rest.z)), pixel * 170.0 / size);
        color = mix(vec3(0.20, 0.15, 0.11), vec3(0.50, 0.41, 0.30), 0.25 + 0.6 * ring);
        shine = 0.18;
    }}
    else if (matter == 2)           // the eye: dark, wet, with the sky in it
    {{
        color = mix(vec3(0.020, 0.014, 0.010), vec3(0.16, 0.085, 0.035), 0.35 * smoothstep(0.3, 0.9, abs(still.x)) * (hairs <= 0.0 ? 0.2 : 1.0));
        vec3 back = reflect(way, n);
        color += 0.20 * smoothstep(0.1, 0.9, back.y) * (1.0 - dark);
        shine = 2.4;
        sharp = 180.0;
        soft = 0.0;
    }}
    else if (matter == 3)
        color = vec3(0.060, 0.050, 0.050), shine = 0.5, sharp = 40.0;
    else if (matter == 4)
        color = vec3(0.82, 0.77, 0.64), shine = 0.4, sharp = 50.0;
    else if (matter == 5)
        color = more.rgb, shine = 0.3, sharp = 40.0;
    else                            // a mane
        color = mix(vec3(0.20, 0.13, 0.09), vec3(0.52, 0.38, 0.24), kept(vec2(rest.z * 300.0, rest.x * 300.0), 0.5)), shine = 0.12;
    float facing = max(dot(n, SUN), 0.0), wrap = max((dot(n, SUN) + soft) / (1.0 + soft), 0.0), edge = pow(1.0 - max(dot(-way, n), 0.0), 3.0), above = 0.55 + 0.45 * n.y;
    vec3 base = color * color, shown = base * (SUNLIGHT * mix(facing, wrap, 0.6) * sun * 1.18 + SKYLIGHT * 1.45 * above + glow * 1.5 + 0.10 * SUNLIGHT * (1.0 - above) * sun);
    shown += SUNLIGHT * sun * shine * 0.30 * pow(max(dot(n, half_), 0.0), sharp) * (facing > 0.0 ? 1.0 : 0.3);
    shown += soft * edge * (0.5 * sqrt(base) + 0.1) * (SKYLIGHT * above + 0.35 * SUNLIGHT * sun * max(dot(way, SUN), 0.0)) * 0.8;       // light caught by the down
    return hazy(screen(shown), deep);
}}
"""


def packed(*values):
    a, b, c = (min(255, max(0, round(v))) for v in values)
    return float(a + 256 * b + 65536 * c)


def parameters(name, size=1., gait=STILL, turn=0., swing=0., nod=0., look=0., tail=0., lean=0., flap=0., late=0.):
    """`params` of the draw of an animal: how its legs go, then the turns of its neck, its tail, its body and its wings, in radians."""
    def angle(a):
        return 255 * (a / MOST_BEND + 1) / 2
    return (packed(turn / 6.283185307179586 % 1 * 255, 255 * swing / MOST_SWING, gait), packed(angle(nod), angle(look), angle(tail)), packed(angle(lean), angle(flap), angle(late)),
            packed(NUMBERS[name], 255 * size / LARGEST, 0))         # above 2 ** 23, a half is lost


def color(heading):
    turn = round(heading / 6.283185307179586 * 65536) % 65536
    return f"#{KIND:02X}{turn >> 8:02X}{turn & 255:02X}"
