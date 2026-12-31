"""Sky, sea and materials of the drowned lands.

params[3]: eye of the camera in the world, then the share of the way down of the sea (fraction)
+ number of the dry room close to the eye, or 0 (units) + rings of chunks which hide the distant relief (tens)
+ 1 when the points of the model are already in the world (hundreds).
param[1]: turn (12 bits) and slope (12 bits) of the camera. With the matrix of the draw, param[4] to param[7], they give
the place in the world of a point of any model. The distant relief holds there the place of the player from the eye.
"""

from . import drowned
from .hotbar import tool_shader
from .orma_shader import MATERIALS, NOISE
from .voxels import CANOPY, CROP, FAR, GLASS, TUFTS
from .wind import windy

OWN = "".join(f"const int M_{name}={getattr(drowned, name)};\n" for name in
              ("TOWER", "ROOFTOP", "CORAL", "KELP", "DECK", "CANVAS", "WEED", "LAMP", "GLOW", "YELLOW", "PAVE", "RUST",
               "BUBBLE", "MEADOW"))


def boxes(part):
    return ",".join("vec3({:.1f},{:.1f},{:.1f})".format(*box[part:part+3]) for box in drowned.BOXES)


SOLID = tool_shader("""
// `p` is a point of the model, whose place in the world is `w`.
vec4 surface(vec3 p, vec3 w, vec3 normal, vec2 uv, float fallen) {
    int item=int(uv.x+.5);
    vec3 n=normalize(normal);
    float away=distance(w,param[3].xyz), level=seaLevel(fallen);
    if(item==M_TUFTS || item==M_KELP && uv.y>4.) {
        float across=p.x*13.;
        if(fract(p.y)>.15+.75*hash2(vec2(floor(across),floor(p.z)+31.*floor(p.y))) || abs(fract(across)-.5)>.42-fract(p.y)*.5) discard;
    }
    bool top=abs(n.y)>.5;
    vec2 cell=top?p.xz:(abs(n.x)>.5?p.zy:p.xy);
    float coarse=soft(cell*.45);
    float fine=QUALITY>0 && away<34.?valueNoise(cell*9.):.5;
    float edge=min(min(fract(cell.x),1.-fract(cell.x)),min(fract(cell.y),1.-fract(cell.y)));
    float joint=smoothstep(0.,.06,edge);
    // What the sea has left turns green little by little.
    float bare=smoothstep(.5,1.,fallen)*smoothstep(level+1.,level+4.,w.y);
    vec3 color=vec3(.5);
    float glowing=0.;
    vec3 grass=mix(vec3(.17,.36,.12),vec3(.45,.64,.24),coarse*.7+fine*.3);
    vec3 sand=mix(vec3(.62,.56,.42),vec3(.90,.83,.64),coarse*.7+fine*.3);
    vec3 rock=mix(vec3(.31,.34,.34),vec3(.60,.61,.56),coarse*.65+fine*.35);
    if(item==M_FAR) {
        color=p.y>60.5?grass:mix(sand,grass,bare*.85);
        color=mix(color,rock,max(smoothstep(.80,.62,n.y),smoothstep(70.,74.,p.y)));
        color=mix(color,sand,smoothstep(1.6,.3,abs(p.y-60.8))*(1.-bare));
    } else if(item==M_MEADOW) color=top?mix(grass,sand,smoothstep(.62,.78,soft(cell*.16+3.))*.8):mix(vec3(.30,.21,.13),vec3(.50,.37,.23),coarse*.6+fine*.4);
    else if(item==M_SAND) {
        float ripple=.5+.5*sin(cell.x*2.1+cell.y*3.7+4.*soft(cell*.3));
        color=mix(sand*(top?.90+.12*ripple:.86),top?grass:sand*.7,bare*(top?.35+.65*smoothstep(.35,.6,coarse):.4));
    } else if(item==M_SOIL || item==M_HUMUS) {
        color=mix(vec3(.24,.17,.10),vec3(.46,.34,.21),(.5+.5*sin(p.x*12.566))*.4+fine*.6);
    } else if(item==M_ROCK) {
        color=rock*(.82+.18*joint);
        if(top) color=mix(color,w.y<level?vec3(.24,.40,.33):grass,.55*smoothstep(.45,.7,coarse));
    } else if(item==M_TOWER) {
        // Rows of windows between bands of concrete, some of them lit by the sky behind.
        vec2 bay=vec2(fract(cell.x*.5),fract((p.y-43.)*.25)), pane=vec2(floor(cell.x*.5),floor((p.y-43.)*.25));
        float glass=step(.16,bay.x)*step(bay.x,.84)*step(.22,bay.y)*step(bay.y,.82), seed=hash2(pane+floor(n.xz*3.)*7.);
        color=mix(vec3(.47,.48,.45),vec3(.72,.71,.64),coarse*.6+fine*.4);
        vec3 window=mix(vec3(.05,.12,.16),vec3(.22,.42,.48),smoothstep(.1,.9,bay.y+.4*seed-.3));
        if(seed>.80) window=vec3(.03,.05,.06);
        color=mix(color,window*(step(.06,abs(bay.x-.5))*.4+.6),glass);
        float ivy=smoothstep(.50,.66,soft(vec2(cell.x*.30,p.y*.12)+7.)+.10*fine);
        color=mix(color,mix(vec3(.10,.24,.10),vec3(.34,.52,.20),fine),ivy*(w.y>level?.92:.25));
        color=mix(color,vec3(.20,.34,.24),w.y<level?.45*smoothstep(.35,.7,soft(cell*.7)):0.);
    } else if(item==M_ROOFTOP || item==M_WEED) {
        color=mix(vec3(.13,.27,.11),vec3(.42,.58,.22),coarse*.6+fine*.4);
        if(item==M_ROOFTOP) color=mix(color,vec3(.56,.56,.50),smoothstep(.62,.74,soft(cell*.33+2.)));
        if(w.y<level) color=mix(color,vec3(.16,.32,.25),.6);
    } else if(item==M_PAVE || item==M_PAD) {
        vec2 slab=abs(fract(cell*.5+.25*step(1.,mod(cell.y,2.)))-.5);
        color=mix(vec3(.46,.46,.42),vec3(.70,.69,.61),coarse*.7+fine*.3)*(.80+.20*smoothstep(.5,.45,max(slab.x,slab.y)));
        if(item==M_PAVE) color=mix(color,w.y<level?vec3(.22,.36,.30):grass,.6*smoothstep(.58,.72,soft(cell*.6+11.)));
    } else if(item==M_HULL) {
        float row=floor(cell.y*2.), shift=fract(cell.x+.5*mod(row,2.));
        float gap=min(min(shift,1.-shift),min(fract(cell.y*2.),1.-fract(cell.y*2.))*.5);
        color=mix(vec3(.66,.66,.60),vec3(.90,.88,.80),coarse*.7+fine*.3)*(.76+.24*(top?joint:smoothstep(0.,.05,gap)));
        if(w.y<level-1.) color=mix(color,vec3(.24,.42,.32),.5*smoothstep(.45,.72,soft(cell*.55+4.)));
    } else if(item==M_RUST) {
        color=mix(vec3(.36,.17,.10),vec3(.70,.38,.20),soft(cell*1.3)*.7+fine*.3)*(.74+.26*joint);
        color=mix(color,vec3(.30,.40,.40),smoothstep(.55,.7,soft(cell*.5+8.))*.7);
        if(edge<.12 && abs(fract(cell.x*4.)-.5)<.12) color*=.7;
    } else if(item==M_DARK || item==M_ORE) {
        color=mix(vec3(.10,.10,.12),vec3(.27,.26,.27),coarse*.6+fine*.4)*(.7+.3*joint);
        if(item==M_ORE) { float vein=smoothstep(.45,.6,soft(cell*3.1)); color=mix(color+.12,vec3(.96,.58,.26),vein); glowing=.25*vein; }
    } else if(item==M_DECK || item==M_FRAME || item==M_TRUNK) {
        float board=item==M_DECK?fract(cell.x*3.):fract(cell.y*2.), grain=valueNoise(vec2(cell.x*(item==M_DECK?9.:1.3),cell.y*(item==M_DECK?.9:7.)));
        color=mix(vec3(.33,.22,.14),vec3(.64,.47,.30),grain*.8+fine*.2)*(.70+.30*smoothstep(0.,.09,min(board,1.-board)));
        if(item==M_FRAME) color*=.72;
    } else if(item==M_CANVAS || item==M_CLOTHING) color=mix(vec3(.82,.77,.64),vec3(.97,.94,.84),fine*.5+.5*coarse)*(.9+.1*step(.06,fract(cell.y*1.5)));
    else if(item==M_BRONZE) color=mix(vec3(.40,.31,.16),vec3(.80,.62,.34),coarse*.6+fine*.4)*(.76+.24*joint);
    else if(item==M_YELLOW) color=mix(vec3(.72,.49,.08),vec3(.98,.76,.20),coarse*.5+fine*.5)*(.72+.28*joint);
    else if(item==M_BLUE) color=mix(vec3(.10,.26,.44),vec3(.22,.48,.68),coarse)*(.76+.24*joint);
    else if(item==M_GLASS) {
        if(edge>.07) opacity=.28;
        color=edge<=.07?vec3(.30,.36,.38):vec3(.62,.86,.90);
    } else if(item==M_RELIC) {
        float line=step(.86,fract(cell.x*.5+floor(cell.y)*.37))+step(.93,fract(cell.y));
        color=mix(vec3(.30,.36,.36),vec3(.52,.58,.55),coarse)*(.75+.25*joint);
        if(line>.5) { color=vec3(.36,.90,.86); glowing=.35; }
    } else if(item==M_CONSOLE) {
        color=mix(vec3(.30,.36,.40),vec3(.50,.57,.58),coarse)*(.74+.26*joint);
        float ring=abs(length(fract(cell)-.5)-.28);
        if(edge>.06 && (ring<.035 || max(abs(fract(cell.x)-.5),abs(fract(cell.y)-.5))<.07)) { color=vec3(.98,.80,.42); glowing=.4; }
    } else if(item==M_CORAL) { color=mix(vec3(.78,.28,.30),vec3(1.,.62,.44),coarse*.5+fine*.5); if(uv.y>2.5) color=mix(vec3(.46,.24,.62),vec3(.86,.60,.94),fine); }
    else if(item==M_KELP || item==M_CROP) color=mix(vec3(.11,.25,.10),vec3(.46,.56,.18),fine*.6+.4*fract(p.y*.3));
    else if(item==M_CANOPY || item==M_LEAF) color=mix(vec3(.09,.27,.12),vec3(.38,.62,.24),coarse*.5+fine*.5)*(.82+.25*n.y);
    else if(item==M_TUFTS) {
        vec3 tip=uv.y>.5?mix(vec3(.34,.56,.32),vec3(.56,.72,.30),bare):vec3(.58,.74,.32);
        color=mix(tip*.4,tip,clamp(fract(p.y)*1.8,0.,1.));
        if(uv.y<.5) color=blossom(p,color,vec3(.98,.56,.48),vec3(.97,.94,.80));
    } else if(item==M_LAMP) { color=vec3(1.,.86,.52); glowing=.9; }
    else if(item==M_GLOW) { color=mix(vec3(.20,.90,.78),vec3(.62,1.,.90),.5+.5*sin(param[0].w*1.7+p.x+p.z)); glowing=.9; }
    else if(item==M_BUBBLE) { color=vec3(.80,.96,1.); glowing=.5; opacity=.5; }
    else if(item==M_SOLAR) color=mix(vec3(.09,.15,.32),vec3(.20,.30,.52),coarse)*(.75+.25*joint);
    else if(item==M_VIOLET) { color=mix(vec3(.30,.20,.55),vec3(.70,.55,.98),fract(p.y*.6+coarse)); glowing=.18; }
    else if(item==M_BULB) color=mix(vec3(.90,.42,.20),vec3(1.,.76,.38),fine);
    else if(item==M_PIPE) color=mix(vec3(.12,.42,.50),vec3(.30,.70,.74),coarse)*(.76+.24*joint);
    else if(item==M_GREEN) { color=vec3(.36,.84,.48); glowing=.35; }
    else if(item==M_RED) { color=vec3(.92,.28,.20); glowing=.25; }
    else if(item==M_SILICA) color=mix(vec3(.62,.68,.68),vec3(.90,.94,.92),fine);
    else if(item==M_BELT) color=vec3(.20,.22,.24);
    else if(item==M_FLUID || item==4) { color=mix(vec3(.05,.36,.46),vec3(.42,.84,.88),soft(cell*3.+vec2(param[0].w*.35,param[0].w*.2))); opacity=.7; }
    else if(item==9 || item==5) { color=vec3(1.,.82,.36); glowing=.45; }
    else if(item==2 || item==6) color=vec3(.54,.56,.58);
    else if(item==3) color=vec3(.30,.20,.14);
    else if(item==16) color=vec3(.20,.40,.52);
    else if(item==17) color=vec3(.72,.50,.36);
    else if(item==18) color=vec3(.92,.86,.68);
    float corner=1.-.17*clamp(uv.y,0.,3.);
    if(item==M_TUFTS || item==M_CORAL || item==M_KELP || item==M_TOWER && uv.y>5.) corner=1.;
    float under=clamp((level-w.y)*.05,0.,1.), sun=max(dot(n,normalize(param[0].xyz)),0.)*(1.-.55*under);
    // The water scatters the light: the shadows fade with the depth.
    sun*=mix(.32+.68*sunlight(),1.,clamp((level-w.y)*.08,0.,1.));
    vec3 ambient=mix(vec3(.50,.60,.68),vec3(.54,.72,.78),under)*(.86+.20*n.y);
    return vec4(mix(color*(ambient+vec3(.76,.70,.56)*sun)*corner,color*1.2,glowing),glowing);
}
""")

DROWNED_SHADER = windy(MATERIALS+OWN+NOISE+f"""
const int ROOMS={len(drowned.BOXES)};
const vec3 LOWER[{len(drowned.BOXES)}]=vec3[]({boxes(0)});
const vec3 UPPER[{len(drowned.BOXES)}]=vec3[]({boxes(3)});
const vec3 SUN=vec3(.400,.820,-.410);
float seaLevel(float fallen) {{ return mix({drowned.HIGH:.2f},{drowned.LOW:.2f},min(1.,fallen/.99)); }}
"""+"""
float soft(vec2 p) { return QUALITY==0?valueNoise(p): .62*valueNoise(p)+.38*valueNoise(p*2.7+7.); }
// Mist over the sea, by distance.
float mist(float away) { return .80*pow(smoothstep(60.,430.,away),.8)+.20*smoothstep(400.,1500.,away); }
// Sky mirrored by the water: its clouds are blurred by the waves.
vec3 mirrored(vec3 d) {
    float up=max(d.y,0.);
    float veil=smoothstep(.40,.75,valueNoise(d.xz/(d.y+.25)*1.5));
    return mix(mix(vec3(.72,.85,.91),vec3(.16,.42,.76),pow(up,.52)),vec3(.86,.93,.96),.35*veil);
}
vec3 sky(vec3 d) {
    float up=max(d.y,0.);
    vec3 color=mix(vec3(.72,.85,.91),vec3(.16,.42,.76),pow(up,.52));
    if(d.y>.015) {
        // Clouds made of blocks, over a veil.
        vec2 plane=d.xz/(d.y+.10)*3.2+vec2(param[0].w*.010,0.);
        vec2 block=floor(plane*3.)/3.;
        float mass=.6*valueNoise(block*.55)+.4*valueNoise(block*1.35+4.);
        float puff=smoothstep(.60,.66,mass)*smoothstep(.015,.14,d.y);
        color=mix(color,mix(vec3(.80,.87,.92),vec3(1.,.99,.96),smoothstep(.62,.76,mass)),puff*.88);
    }
    float glow=max(dot(d,SUN),0.);
    return color+vec3(1.,.90,.68)*(smoothstep(.9972,.9984,glow)*.9+.24*pow(glow,60.)+.10*pow(glow,6.));
}
// Colour of the water looked through, from bright shallows to the abyss.
vec3 depths(float below) { return mix(mix(vec3(.16,.60,.66),vec3(.07,.41,.56),smoothstep(0.,16.,below)),vec3(.045,.21,.35),smoothstep(12.,40.,below)); }
vec3 through(vec3 color, float length_, float below) {
    vec3 left=exp(-vec3(.105,.032,.025)*length_);
    return color*left+depths(below)*(1.-exp(-.030*length_));
}
vec3 wave(vec2 p, float away) {
    float time=param[0].w, force=.13/(1.+away*.022);
    vec2 a=p*.34+vec2(time*.42,time*.23), b=p*.91-vec2(time*.37,-time*.51);
    vec2 slope=vec2(valueNoise(a+vec2(.6,0.))-valueNoise(a-vec2(.6,0.)),valueNoise(a+vec2(0.,.6))-valueNoise(a-vec2(0.,.6)));
    if(QUALITY>0) slope+=.6*vec2(valueNoise(b+vec2(.5,0.))-valueNoise(b-vec2(.5,0.)),valueNoise(b+vec2(0.,.5))-valueNoise(b-vec2(0.,.5)));
    return normalize(vec3(-slope.x*force*3.,1.,-slope.y*force*3.));
}
// Surface seen from above, over what lies `behind`.
vec3 above(vec3 behind, vec3 hit, vec3 d, float away, float shallow) {
    vec3 n=wave(hit.xz,away);
    float facing=max(-dot(d,n),0.), mirror=.03+.97*pow(1.-facing,5.);
    vec3 back=reflect(d,n); back.y=abs(back.y);
    vec3 color=mix(behind,mirrored(back),min(.80,mirror));
    color+=vec3(1.,.93,.76)*pow(max(dot(back,SUN),0.),220.)*1.2;
    // Foam where the water touches something.
    float lace=valueNoise(hit.xz*3.1+vec2(param[0].w*.5,-param[0].w*.3));
    return mix(color,vec3(.93,.98,.98),.75*smoothstep(.55,.05,shallow+.35*lace));
}
"""+SOLID+"""
// Part of the segment from the eye to a point which crosses a dry room.
float dryShare(int room, vec3 eye, vec3 p) {
    if(room<1 || room>ROOMS) return 0.;
    vec3 way=p-eye; way+=vec3(lessThan(abs(way),vec3(1e-4)))*2e-4;
    vec3 a=(LOWER[room-1]-.02-eye)/way, b=(UPPER[room-1]+.02-eye)/way, low=min(a,b), high=max(a,b);
    return max(0.,min(min(high.x,min(high.y,high.z)),1.)-max(max(low.x,max(low.y,low.z)),0.));
}
// Place of a point of the model from the eye, in the world.
vec3 fromEye(vec3 p) {
    vec4 clip=param[4]*p.x+param[5]*p.y+param[6]*p.z+param[7];
    float size=length(vec3(param[4].w,param[5].w,param[6].w));
    vec3 seen=vec3(clip.x*size/length(vec3(param[4].x,param[5].x,param[6].x)),
                   -clip.y*size/length(vec3(param[4].y,param[5].y,param[6].y)),clip.w);
    vec3 code=floor(param[1].rgb*255.+.5);
    float turn=(code.r*16.+floor(code.g/16.))*6.2831853/4096., slope=(mod(code.g,16.)*256.+code.b)*3.1415927/4095.-1.5707963;
    float flat_=seen.z*cos(slope)-seen.y*sin(slope);
    return vec3(seen.x*cos(turn)+flat_*sin(turn),seen.y*cos(slope)+seen.z*sin(slope),flat_*cos(turn)-seen.x*sin(turn));
}
vec4 shade(vec3 q, vec3 normal, vec2 uv) {
    if(param[3].w<-.5) return surface(q,q,normal,uv,0.);
    int item=int(uv.x+.5);
    float fallen=fract(param[3].w), level=seaLevel(fallen);
    int room=int(mod(floor(param[3].w),10.)+.5);
    vec3 eye=param[3].xyz, d, p=q;
    bool dome=item==19;
    if(dome) {
        d=normalize(-normal);
        float beneath=level-eye.y;
        if(beneath<0.) {
            vec3 color=sky(d);
            if(d.y<-.0008) {
                float away=-beneath/-d.y;
                vec3 sea=above(depths(26.),eye+d*away,d,away,9.);
                color=mix(sea,vec3(.72,.85,.91),mist(away));
            }
            return vec4(color,1.);
        }
        float reach=d.y>.02?min(beneath/d.y,400.):400.;
        vec3 color=vec3(0.);
        if(d.y>.02) {
            vec2 hit=eye.xz+d.xz*reach;
            float shimmer=pow(.5+.5*soft(hit*.7+vec2(param[0].w*.5,param[0].w*.3)),3.);
            color=mix(depths(2.),vec3(.80,.97,1.),smoothstep(.45,.85,d.y)*(.45+.8*shimmer));
        }
        return vec4(through(color,reach,beneath-min(0.,d.y)*20.),1.);
    }
    if(item==M_FAR || item==M_TOWER && uv.y>5.) {
        // The distant relief leaves room for the blocks near the player.
        vec2 gap=abs(p.xz-eye.xz-(floor(param[1].rg*255.+.5)-127.));
        if(max(gap.x,gap.y)<floor(mod(param[3].w,100.)*.1)*16.-2.) discard;
    }
    if(param[3].w<100.) p=eye+fromEye(q);
    vec4 solid=surface(q,p,normal,uv,fallen);
    vec3 color=solid.rgb;
    float away=distance(p,eye);
    d=(p-eye)/max(away,.001);
    // The lights which show the way pierce the water.
    if(item==9 && param[1].a<.99) away=min(away,6.+.02*away);
    float under=level-p.y, sunk=level-eye.y;
    float dry=dryShare(room,eye,p);
    bool sheltered=room>0 && all(greaterThan(p,LOWER[max(room,1)-1]-.05)) && all(lessThan(p,UPPER[max(room,1)-1]+.05));
    if(under>0. && !sheltered) {
        // Moving net of light on the bed, and the dimness of the depths.
        float net=0.;
        if(QUALITY>0 && normal.y>.3 && under<24. && away<90.) {
            vec2 q=p.xz*.55+vec2(p.y*.2);
            float a=valueNoise(q+vec2(param[0].w*.35,0.)), b=valueNoise(q*1.3-vec2(0.,param[0].w*.31)+5.);
            net=pow(1.-abs(a-b),9.)*exp(-under*.07);
        }
        color=mix(color*mix(vec3(1.),vec3(.62,.86,.92),smoothstep(0.,26.,under)),color,solid.a)+vec3(.55,.62,.50)*net*.55;
        // The lamp of the diver, or of the submarine.
        color+=solid.rgb*vec3(1.,.88,.66)*.75*smoothstep(8.,22.,sunk)*exp(-away*.075)*max(.25,dot(normalize(normal),-d));
    } else if(sheltered) color*=vec3(.98,.90,.76);
    if(sunk<=0. && under<=0.) {
        color=mix(color,vec3(.72,.85,.91),pow(smoothstep(50.,430.,away),.8)*.80);
    } else if(sunk<=0.) {
        float share=-sunk/(under-sunk), first=away*share;
        vec3 hit=eye+d*first;
        color=above(through(color,(away-first)*.85,under),hit,d,first,under+.04*first);
        color=mix(color,vec3(.72,.85,.91),mist(first));
    } else if(under<=0.) {
        float first=away*sunk/(sunk-under);
        color=through(mix(color,vec3(.80,.97,1.),.25),first*(1.-dry),sunk*.5);
    } else color=through(color,away*(1.-dry),mix(sunk,under,.5));
    return vec4(color,1.);
}
""", (TUFTS,), (CANOPY,), (CROP, drowned.KELP), wet="uv.y>.5", copy="param[3].w<100.",
                       clear=(FAR, GLASS, drowned.BUBBLE), sun=(.40, .82, -.41))
