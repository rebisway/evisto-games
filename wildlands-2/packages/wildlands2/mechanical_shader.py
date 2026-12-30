"""Sky, light and materials of the mechanical world, from the rust to the walking titan.

params[3]: position of the player from the origin of the model, then awakening (fraction, 0 to 1; above .98 the titan walks)
+ dusk (units, 0 to 9) + rings of chunks which hide the distant relief (tens).
"""

from . import mechanical
from .hotbar import tool_shader
from .orma_shader import MATERIALS, NOISE
from .voxels import CANOPY, CROP, CROWN, FAR, GLASS, TUFTS
from .wind import windy

OWN = "".join(f"const int M_{name}={getattr(mechanical, name)};\n" for name in
              ("PLATE", "RUST", "STEEL", "GRATE", "BRICK", "TIMBER", "BRASS", "TEAL", "WINDOW", "COAL", "SEAM", "KEEL", "BALLAST",
               "SHUTTER", "MOSS", "VEIN"))

MECHANICAL_SHADER = windy(tool_shader(MATERIALS+OWN+NOISE+"""
float soft(vec2 p) { return QUALITY==0?valueNoise(p): .62*valueNoise(p)+.38*valueNoise(p*2.7+7.); }
vec3 haze(float awake, float dusk) {
    vec3 day=mix(vec3(.93,.79,.55),vec3(.72,.85,.90),smoothstep(.1,1.,awake));
    return mix(day,vec3(.30,.24,.34),.1*dusk);
}
// Outlines of the lands which the titan passes, one kind after the other.
float outline(float angle, float way, float kind) {
    float a=valueNoise(vec2(angle*2.1+way,kind)), b=valueNoise(vec2(angle*8.+way*4.,kind+3.));
    if(kind<1.) return .02+.13*a+.03*b;
    if(kind<2.) return .015+.10*smoothstep(.45,.55,a)+.02*b;
    if(kind<3.) return .03+.035*a+.05*step(.62,valueNoise(vec2(floor(angle*14.+way*7.),kind)))*b;
    return .02+.05*a+.16*pow(b*a,1.6);
}
vec3 sky(vec3 d, float awake, float dusk) {
    float up=max(d.y,0.), night=.1*dusk;
    vec3 low=haze(awake,dusk);
    vec3 high=mix(mix(vec3(.24,.47,.55),vec3(.14,.40,.68),awake),vec3(.05,.06,.18),night);
    vec3 color=mix(low,high,pow(up,.52));
    // The moon, large and pale, and the sun behind the smoke.
    vec3 moon=normalize(vec3(.58,.34,.66));
    float near=dot(d,moon);
    vec2 crater=vec2(dot(d,normalize(cross(moon,vec3(0.,1.,0.)))),d.y)*26.;
    color=mix(color,mix(vec3(.96,.93,.84),vec3(.80,.78,.74),soft(crater)),smoothstep(.9925,.9935,near)*(.42+.55*night));
    color+=vec3(.95,.92,.8)*.12*pow(max(near,0.),22.);
    vec3 toSun=normalize(vec3(-.55,.62,-.42));
    float glow=max(dot(d,toSun),0.);
    color+=vec3(1.,.86,.55)*(smoothstep(.9975,.9988,glow)+.30*pow(glow,30.)+.14*pow(glow,4.))*(1.-.96*night);
    if(night>.3 && d.y>.05) {
        vec2 grid=(abs(d.y)>.55?d.xz/d.y:vec2(atan(d.x,d.z)*2.4,d.y*2.6))*38., cell=floor(grid);
        color+=vec3(.9,.92,1.)*step(.92,hash2(cell))*smoothstep(.2,.02,length(fract(grid)-.5))*night;
    }
    // Lands on the horizon: still ones, then the ones which go by on both sides.
    float walking=smoothstep(.975,.985,awake), clock=param[0].w;
    float turn=floor(clock/80.), blend=smoothstep(.85,1.,fract(clock/80.));
    float kind=mod(turn,4.), next=mod(turn+1.,4.), far=0., close=0.;
    if(d.y<.4) {
        float angle=atan(d.x,d.z), way=clock*.022;
        // The circle closes behind: the last stretch melts into the first one.
        float join=smoothstep(2.4,3.1416,angle), side=smoothstep(-.3,.3,d.x);
        for(int part=0;part<2;part++) {
            float share=part==0?1.-join:join, a=(part==0?angle:angle-6.2832)*3.;
            if(share<=0.) continue;
            if(walking<.5) {
                far+=share*.8*outline(a,0.,3.);
                close+=share*.6*outline(a+5.,0.,0.);
            }
            else for(int flank=0;flank<2;flank++) {
                float weight=share*(flank==0?1.-side:side), go=flank==0?-way:way;
                if(weight<=0.) continue;
                far+=weight*(blend>0.?mix(outline(a,go,kind),outline(a,go,next),blend):outline(a,go,kind));
                close+=weight*.55*(blend>0.?mix(outline(a+4.,go*2.4,next),outline(a+4.,go*2.4,kind),blend):outline(a+4.,go*2.4,next));
            }
        }
    }
    vec3 land=mix(vec3(.55,.52,.52),vec3(.42,.55,.62),awake);
    if(walking>.5) land=mix(land,kind<1.?vec3(.38,.52,.58):kind<2.?vec3(.78,.55,.36):kind<3.?vec3(.40,.56,.40):vec3(.60,.58,.74),.6);
    color=mix(color,mix(low,land,.42)*(1.-.45*night),1.-smoothstep(far-.004,far+.002,d.y));
    color=mix(color,mix(low,land*.8,.66)*(1.-.45*night),1.-smoothstep(close-.004,close+.002,d.y));
    // Bands of smoke, and the sea of mist under the edge.
    if(up>.01) {
        vec2 veil=d.xz/(d.y+.16);
        float cloud=soft(veil*.75+vec2(clock*(.006+.05*walking),2.))*.7+.3*soft(veil*2.1-vec2(clock*.012,0.));
        color=mix(color,mix(vec3(1.,.94,.82),vec3(.34,.28,.40),night),smoothstep(.52,.86,cloud)*.55*smoothstep(.02,.22,d.y));
    }
    float sea=smoothstep(.015,-.10,d.y);
    vec2 waves=d.xz/(abs(d.y)+.06);
    color=mix(color,mix(low,vec3(1.,.96,.88)*(1.-.6*night),.45*soft(waves*1.3+vec2(clock*.02,walking*clock*.066))),sea);
    return color;
}
vec3 rivets(vec3 color, vec2 cell, float size) {
    vec2 plate=fract(cell/size)*size, away=min(plate,size-plate);
    float seam=smoothstep(.0,.05,min(away.x,away.y));
    vec2 stud=abs(vec2(fract(cell.x*2.)-.5,fract(cell.y*2.)-.5));
    float border=step(min(away.x,away.y),.22);
    float dot_=smoothstep(.16,.10,length(stud))*border;
    return color*(.62+.38*seam)*(1.+.30*dot_);
}
vec4 shade(vec3 p, vec3 normal, vec2 uv) {
    int item=int(uv.x+.5);
    vec3 n=normalize(normal);
    float awake=fract(param[3].w), dusk=mod(floor(param[3].w),10.), night=.1*dusk;
    if(item==19) return vec4(sky(-n,awake,dusk),1.);
    float away=distance(p,param[3].xyz);
    if(item==M_FAR || item==M_CROWN) {
        vec2 gap=abs(p.xz-param[3].xz);
        if(max(gap.x,gap.y)<floor(param[3].w*.1)*16.-2.) discard;
    }
    if(item==M_TUFTS) {
        float across=p.x*13.;
        if(fract(p.y)>.12+.45*hash2(vec2(floor(across),floor(p.z)+31.*floor(p.y))) || abs(fract(across)-.5)>.42-fract(p.y)*.5) discard;
    }
    bool land=param[3].y>25.;                     // the ground, whose origin is the one of the world
    bool top=abs(n.y)>.5;
    vec2 cell=top?p.xz:(abs(n.x)>.5?p.zy:p.xy);
    float coarse=soft(cell*.45);
    float fine=QUALITY>0 && away<34.?valueNoise(cell*9.):.5;
    float edge=min(min(fract(cell.x),1.-fract(cell.x)),min(fract(cell.y),1.-fract(cell.y)));
    float joint=smoothstep(0.,.06,edge);
    float stain=soft(p.xz*.06+vec2(p.y*.11,3.));
    float clean=smoothstep(.05,.95,awake);
    vec3 rust=mix(vec3(.42,.20,.11),vec3(.78,.44,.22),coarse*.7+fine*.3);
    vec3 grass=mix(vec3(.24,.36,.14),vec3(.52,.62,.24),coarse*.7+fine*.3);
    vec3 color=vec3(.5);
    float glowing=0.;
    if(item==M_FAR) {
        float patch_=valueNoise(p.xz*.1+vec2(3.,0.));
        color=n.y<.8?rust*.9:p.y>81.?mix(vec3(.40,.42,.42),vec3(.62,.60,.55),coarse):patch_<.56?grass:rust;
        if(p.y<58.) color=mix(vec3(.20,.21,.24),vec3(.38,.36,.35),coarse);
    } else if(item==M_MOSS) color=mix(grass,rust,.28*smoothstep(.55,.75,stain));
    else if(item==M_RUST) {
        color=rust;
        if(!top) color=rivets(rust,cell,4.)*(.86+.16*sin(p.y*1.57));
    } else if(item==M_PLATE) color=rivets(mix(mix(vec3(.40,.43,.44),vec3(.62,.62,.58),coarse),rust,.42*smoothstep(.4,.65,stain)*(1.-.5*clean)),cell,2.);
    else if(item==M_STEEL || item==M_FRAME) color=rivets(mix(vec3(.32,.35,.38),vec3(.56,.58,.58),coarse*.7+fine*.3),cell,1.);
    else if(item==M_KEEL) color=rivets(mix(mix(vec3(.32,.37,.41),vec3(.54,.56,.55),coarse),rust,.35*smoothstep(.45,.7,stain)),cell,4.);
    else if(item==M_GRATE) {
        vec2 bar=abs(fract(cell*4.)-.5);
        color=mix(vec3(.24,.25,.27),vec3(.55,.54,.50),step(.33,max(bar.x,bar.y)))*(.72+.28*joint);
    } else if(item==M_BRICK) {
        float row=floor(cell.y*4.);
        vec2 brick=vec2(fract(cell.x*2.+.5*mod(row,2.)),fract(cell.y*4.));
        float gap=min(min(brick.x,1.-brick.x)*.5,min(brick.y,1.-brick.y)*.25);
        color=mix(vec3(.46,.24,.17),vec3(.74,.42,.29),.5*coarse+.5*hash2(vec2(floor(cell.x*2.+.5*mod(row,2.)),row)));
        color=mix(vec3(.62,.55,.46),color,away<70.?smoothstep(.02,.05,gap):.85);
    } else if(item==M_TIMBER || item==M_BARK_ || item==M_TRUNK) {
        float grain=valueNoise(vec2(cell.x*1.1,cell.y*7.));
        color=mix(vec3(.36,.23,.14),vec3(.62,.43,.27),grain*.75+fine*.25)*(.74+.26*joint);
    } else if(item==M_BRASS || item==M_BRONZE) color=mix(vec3(.58,.40,.15),vec3(.96,.76,.38),coarse*.6+fine*.4)*(.78+.22*joint);
    else if(item==M_TEAL) color=mix(vec3(.12,.38,.38),vec3(.24,.58,.55),coarse*.7+fine*.3)*(.76+.24*joint);
    else if(item==M_WINDOW) {
        vec2 pane=abs(fract(cell*2.)-.5);
        color=max(pane.x,pane.y)>.43?vec3(.26,.18,.12):mix(vec3(.98,.76,.36),vec3(1.,.90,.62),fract(cell.y));
        glowing=max(pane.x,pane.y)>.43?0.:.35+.5*night;
    } else if(item==M_COAL || item==M_DARK) color=mix(vec3(.09,.09,.11),vec3(.28,.27,.30),smoothstep(.4,.8,coarse*.5+fine*.6));
    else if(item==M_ORE) color=mix(vec3(.44,.28,.20),mix(vec3(.90,.52,.24),vec3(.30,.66,.54),step(.6,fine)),smoothstep(.42,.6,soft(cell*3.1)));
    else if(item==M_BALLAST) color=mix(vec3(.40,.35,.30),vec3(.66,.58,.48),valueNoise(cell*5.))*(.9+.2*fine);
    else if(item==M_ROAD) {
        vec2 slab=abs(fract(cell*vec2(.5,1.)+vec2(.5*mod(floor(cell.y),2.),0.))-.5);
        color=mix(vec3(.60,.50,.36),vec3(.84,.73,.54),coarse)*(.80+.20*smoothstep(.5,.44,max(slab.x,slab.y)))*(.9+.2*fine);
    } else if(item==M_PAD) {
        color=mix(vec3(.54,.50,.44),vec3(.78,.72,.62),coarse)*(.76+.24*joint)*(.92+.16*fine);
    } else if(item==M_SHUTTER) {
        color=mix(vec3(.30,.36,.38),vec3(.52,.56,.55),.5+.5*sin(cell.y*25.))*(.85+.2*coarse);
        if(fract(cell.y*.5)<.08) color=vec3(.85,.62,.24);
    } else if(item==M_HULL) color=mix(vec3(.76,.68,.54),vec3(.95,.89,.75),coarse*.7+fine*.3)*(.80+.20*joint);
    else if(item==M_BLUE) color=mix(vec3(.16,.34,.52),vec3(.28,.52,.68),coarse)*(.76+.24*joint);
    else if(item==M_GLASS) {
        vec2 pane=fract(cell*.5*2.);
        float bar=min(min(pane.x,1.-pane.x),min(pane.y,1.-pane.y));
        if(bar>.08) opacity=hash2(floor(cell)+3.)>.35?.2:.45;
        color=bar<=.08?vec3(.50,.38,.18):vec3(.70,.88,.86);
        glowing=bar<=.08?0.:.2;
    } else if(item==M_CONSOLE) {
        color=mix(vec3(.38,.25,.15),vec3(.56,.38,.23),coarse)*(.74+.26*joint);
        float ring=length(fract(cell)-.5);
        if(edge>.05 && ring<.34) { color=ring>.27?vec3(.94,.74,.34):vec3(.95,.91,.78); if(ring<.27 && abs(fract(cell.x)-.5)<.035 && fract(cell.y)>.48) color=vec3(.55,.12,.08); glowing=.15; }
    } else if(item==M_RELIC || item==M_SOLAR) { color=mix(vec3(.20,.60,.62),vec3(.40,.86,.80),coarse); glowing=.25; }
    else if(item==M_SEAM) { color=mix(vec3(1.,.44,.14),vec3(1.,.82,.40),soft(cell*2.+param[0].w*.3)); glowing=.75; }
    else if(item==M_VEIN) {
        float beat=pow(.5+.5*sin(param[0].w*4.2-length(p.xz-vec2(352.5))*.35),6.);
        color=mix(vec3(.44,.22,.12),vec3(1.,.70,.28),.25+.75*beat); glowing=.3+.6*beat; }
    else if(item==M_VIOLET) { color=mix(vec3(.30,.20,.52),vec3(.66,.50,.92),fract(p.y*.6+coarse)); glowing=.18; }
    else if(item==M_SILICA) color=mix(vec3(.62,.60,.56),vec3(.93,.91,.84),fine);
    else if(item==M_SOIL || item==M_HUMUS) color=mix(vec3(.26,.18,.11),vec3(.48,.35,.22),(.5+.5*sin(p.x*12.566))*.5+fine*.5);
    else if(item==M_TUFTS) { vec3 tip=mix(vec3(.72,.62,.28),vec3(.58,.76,.32),clean); color=mix(tip*.42,tip,clamp(fract(p.y)*1.8,0.,1.)); color=blossom(p,color,vec3(.94,.42,.22),vec3(.98,.88,.60)); }
    else if(item==M_CROWN) color=mix(vec3(.16,.32,.17),vec3(.28,.46,.22),coarse);
    else if(item==M_CANOPY || item==M_LEAF) color=mix(vec3(.12,.28,.13),vec3(.38,.56,.24),coarse*.5+fine*.5)*(.82+.25*n.y);
    else if(item==M_CROP) color=mix(vec3(.22,.36,.12),vec3(.56,.70,.26),fine);
    else if(item==M_BULB) { color=mix(vec3(.90,.44,.18),vec3(1.,.76,.36),fine); glowing=.2; }
    else if(item==M_PIPE) color=mix(vec3(.62,.34,.18),vec3(.92,.60,.36),coarse)*(.9+.15*fine);
    else if(item==M_GREEN) { color=vec3(.42,.90,.44); glowing=.45; }
    else if(item==M_RED) { color=vec3(.95,.26,.14); glowing=.3; }
    else if(item==M_CLOTHING) color=mix(vec3(.86,.84,.78),vec3(.97,.95,.90),fine);
    else if(item==M_BELT) color=mix(vec3(.18,.17,.17),vec3(.32,.29,.27),fine);
    else if(item==M_FLUID || item==4) {
        vec2 flow=cell*2.2+vec2(param[0].w*.3,-param[0].w*.7);
        float wave=soft(flow);
        color=mix(vec3(.10,.42,.50),vec3(.50,.84,.86),wave)+vec3(.18)*smoothstep(.72,.85,wave);
        float slant=1.-abs(normalize(p-param[3].xyz-vec3(0.,1.6,0.)).y);
        opacity=mix(.58,.96,slant*slant*slant);
    }
    else if(item==9 || item==5) { color=vec3(1.,.80,.34); glowing=.40; }
    else if(item==2 || item==6) color=vec3(.56,.57,.57);
    else if(item==3) color=vec3(.32,.21,.14);
    else if(item==16) color=vec3(.44,.28,.18);
    else if(item==17) color=vec3(.72,.50,.36);
    else if(item==18) color=vec3(.30,.36,.38);
    // Polished again, the metals shine a little.
    float sun=max(dot(n,normalize(vec3(-.55,.86,-.42))),0.);
    float corner=item==M_TUFTS || item==M_CROWN?1.:1.-.16*clamp(uv.y,0.,3.);
    bool deep=land && p.y<59.8 && p.y>29. && distance(p.xz,vec2(352.5))<27.;
    vec3 ambient=mix(mix(vec3(.60,.57,.52),vec3(.60,.66,.70),clean),vec3(.36,.34,.50),night)*(.85+.20*n.y);
    vec3 beam=mix(vec3(.72,.60,.42),vec3(.24,.24,.40),night);
    if(deep) {
        float beat=pow(.5+.5*sin(param[0].w*4.2),8.);
        float reach=1.-smoothstep(4.,24.,distance(p,vec3(352.5,38.,352.5)));
        ambient=vec3(.86,.76,.64)*(.9+.12*n.y)+vec3(.55,.30,.10)*reach*(.5+.5*beat);
        beam=vec3(.30,.26,.20);
    }
    if(!deep) sun*=.32+.68*sunlight();
    vec3 lit=color*(ambient+beam*sun)*corner;
    color=mix(lit,color*1.18,glowing);
    vec3 air=haze(awake,dusk);
    if(!deep) color=mix(color,air,pow(smoothstep(45.,430.,away),.75)*.80);
    else color=mix(color,vec3(.58,.42,.28),.35*smoothstep(8.,60.,away));
    if(land && p.y<54. && !deep) color=mix(color,air,smoothstep(52.,24.,p.y)*.92);
    return vec4(color,1.);
}
""".replace(" || item==M_BARK_", "")), (TUFTS,), (CANOPY,), (CROP,),
                          clear=(FAR, CROWN, GLASS))
