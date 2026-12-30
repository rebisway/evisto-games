"""Wind in the grass and the leaves, and current in the weeds: the graphics card moves the vertices."""

START = "    vec3 n=normalize(normal);\n"
MOVES = {}                   # shader -> its function for the vertices

# Both functions depend on the place alone: the shader of the pixels takes the motion off to find the pattern of a leaf.
BREEZE = """
float gust(vec2 p) { return .65+.35*sin(param[0].w*.45-dot(p,vec2(.06,.045))); }
// Blades stand on a whole height, which stays still. In the water they are slower and bend further.
vec3 bent(vec3 p, bool wet) {
    float t=param[0].w*(wet?.55:1.), high=fract(p.y);
    vec2 way=vec2(.35+sin(t*1.9+p.x*.35+p.z*.27),.2+.6*cos(t*1.5+p.x*.22-p.z*.31));
    way*=high*(wet?.26:.17)*gust(p.xz);
    return vec3(way.x,0.,way.y);
}
vec3 flutter(vec3 p) {
    float t=param[0].w;
    return .045*gust(p.xz)*vec3(sin(t*1.6+p.x*.9+p.y*.7),.4*sin(t*2.3+p.z*1.1+p.x*.5),cos(t*1.3+p.z*.8+p.y*.6));
}
"""


def among(items):
    return " || ".join(f"item=={item}" for item in items) or "false"


def windy(shader, grass, leaves=(), stems=(), wet="false", copy="param[3].y<25."):
    """The shader with its plants in the wind.

    grass: cards of blades; leaves: blocks of foliage; stems: thin plants held by their foot. `wet` tells the blades
    under water. `copy` tells the models from the blocks of the ground, which never move.
    """
    moving = f"({copy}) && ({among(leaves)})"
    vertex = BREEZE+f"""
vec3 move(vec3 position, vec3 normal, vec2 uv, vec3 at) {{
    if(param[3].w<-.5) return position;                  // flags and balls
    int item=int(uv.x+.5);
    if({among(grass)}) return position+bent(position,{wet});
    if({moving}) return position+flutter(position);
    if(({copy}) && ({among(stems)})) return position+flutter(position)*clamp(position.y-at.y,0.,3.);
    return position;
}}
"""
    assert shader.count(START) == 1
    made = BREEZE+shader.replace(START, START+f"""    if({among(grass)}) p-=bent(p-bent(p,{wet}),{wet});
    else if({moving}) p-=flutter(p);
""")
    MOVES[made] = vertex
    return made
