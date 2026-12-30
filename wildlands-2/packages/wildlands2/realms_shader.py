"""Sky, light and materials of the ten realms, from the broken world to the united one.

params[3]: position of the player from the origin of the model, then harmony (fraction, 0 to 1)
+ dusk around the realm of shadow (units, 0 to 9) + rings of chunks which hide the distant relief (tens).
"""

from . import realms
from .hotbar import tool_shader
from .orma_shader import MATERIALS, NOISE
from .voxels import CANOPY, CROP, CROWN, FAR, GLASS, TUFTS
from .wind import windy

SITES = ",".join(f"vec2({x}.,{z}.)" for x, z in realms.SITES)
OWN = "".join(f"const int M_{name}={getattr(realms, name)};\n" for name in
              ("LAND", "LAVA", "QUARTZ", "EMBER", "DUSKLEAF", "PALELEAF", "CHAR", "BARK", "ESSENCE"))

REALMS_SHADER = windy(tool_shader(MATERIALS+OWN+NOISE+f"const vec2 SITES[10]=vec2[]({SITES});"+"""
const vec3 ESSENCES[10]=vec3[](vec3(.93,.62,.26),vec3(.16,.80,.82),vec3(1.,.36,.10),vec3(.80,.95,1.),vec3(1.,.82,.30),
                               vec3(.56,.36,.95),vec3(.50,.66,.84),vec3(.42,.86,.30),vec3(.24,.42,1.),vec3(1.,.96,.86));
float soft(vec2 p) { return QUALITY==0?valueNoise(p): .62*valueNoise(p)+.38*valueNoise(p*2.7+7.); }
// Share of the colours which a realm got back.
float restored(int index, float harmony) { return smoothstep(.07+.09*float(index),.13+.09*float(index),harmony); }
vec3 mist(float harmony, float dusk) {
    return mix(vec3(.13,.29,.35),vec3(.42,.66,.68),smoothstep(.05,.98,harmony))*(1.-.07*dusk);
}
vec3 sky(vec3 d, float harmony, float dusk) {
    float up=max(d.y,0.), whole=smoothstep(.05,.98,harmony);
    vec3 low=mist(harmony,dusk);
    vec3 color=mix(low,mix(vec3(.015,.05,.10),vec3(.05,.17,.30),whole),pow(up,.55));
    // Nebula: teal veils, and the glow of the forge towards the north-east.
    vec2 veil=d.xz/(abs(d.y)+.45);
    float cloud=soft(veil*1.7+vec2(param[0].w*.004,3.)), thread=soft(veil*4.3-vec2(0.,param[0].w*.006));
    color+=vec3(.06,.42,.45)*pow(cloud,2.6)*(.35+.9*thread)*smoothstep(-.05,.3,d.y);
    float forge=max(dot(normalize(d),normalize(vec3(.62,.10,-.76))),0.);
    color+=vec3(1.,.42,.12)*(.34*pow(forge,5.)*(.5+.8*cloud)+.18*pow(forge,24.));
    // Stars, hidden by the mist.
    if(d.y>.02) {
        vec2 grid=(abs(d.y)>.55?d.xz/d.y:vec2(atan(d.x,d.z)*2.4,d.y*2.6))*38.;
        vec2 cell=floor(grid);
        float seed=hash2(cell), away=length(fract(grid)-.5-.3*vec2(hash2(cell+7.)-.5,hash2(cell+13.)-.5));
        float shine=.65+.35*sin(param[0].w*(.6+seed*2.)+seed*40.);
        color+=vec3(.85,.95,1.)*step(.90,seed)*smoothstep(.17,.02,away)*shine*smoothstep(.04,.35,d.y)*(1.-.4*whole);
    }
    // A pale sun, clearer as the world comes back together.
    vec3 toSun=normalize(vec3(-.55,.62,-.42));
    float glow=max(dot(d,toSun),0.);
    color+=vec3(1.,.90,.68)*(smoothstep(.9965,.9985,glow)*(.35+.65*whole)+.20*pow(glow,30.)+(.05+.12*whole)*pow(glow,5.));
    // The abyss.
    color=mix(color,low,smoothstep(.02,-.16,d.y));
    return color*(1.-.055*dusk);
}
int closest(vec2 p) {
    int best=0; float away=1e9;
    for(int i=0;i<10;i++) { float d=distance(p,SITES[i]); if(d<away) { away=d; best=i; } }
    return best;
}
// Ground of a realm; `side` is one on the cliffs.
vec3 land(int index, vec2 cell, float height, float side, float coarse, float fine, float harmony) {
    vec3 low=vec3(.5), high=vec3(.6);
    if(index==0) { low=vec3(.46,.31,.17); high=vec3(.76,.57,.33); }
    else if(index==1) { low=vec3(.20,.36,.27); high=vec3(.42,.62,.44); }
    else if(index==2) { low=vec3(.13,.10,.11); high=vec3(.36,.27,.26); }
    else if(index==3) { low=vec3(.58,.68,.66); high=vec3(.86,.91,.86); }
    else if(index==4) { low=vec3(.66,.53,.34); high=vec3(.95,.86,.62); }
    else if(index==5) { low=vec3(.17,.15,.30); high=vec3(.36,.32,.56); }
    else if(index==6) { low=vec3(.26,.32,.39); high=vec3(.52,.59,.66); }
    else if(index==7) { low=vec3(.17,.33,.11); high=vec3(.45,.62,.23); }
    else if(index==8) { low=vec3(.20,.25,.44); high=vec3(.44,.51,.72); }
    else { low=vec3(.44,.42,.38); high=vec3(.69,.66,.58); }
    float alive=restored(index,harmony);
    if(index==9) { low=mix(low,vec3(.20,.42,.24),alive); high=mix(high,vec3(.56,.76,.42),alive); }
    if(side>.5) {
        float strata=valueNoise(vec2(height*1.35,1.5))*.65+.35*valueNoise(vec2(height*4.1,cell.x*.12));
        low*=mix(vec3(.62),vec3(.78,.66,.58),index==7||index==1?1.:0.);
        high*=mix(vec3(.80),vec3(.92,.74,.62),index==7||index==1?1.:0.);
        return mix(low,high,strata)*(.84+.24*fine)*(.80+.20*alive);
    }
    vec3 color=mix(low,high,coarse*.72+fine*.28);
    if(index==2) color=mix(color,vec3(.80,.24,.06),smoothstep(.72,.80,soft(cell*.9+5.))*(.55-.45*alive));
    if(index==8) color=mix(color,vec3(.86,.72,.42),.35*smoothstep(.06,.0,abs(fract(length(cell-SITES[8])*.125)-.5)));
    float grey=dot(color,vec3(.33));
    return mix(mix(vec3(grey),color,.55)*.86,color,alive);
}
vec4 shade(vec3 p, vec3 normal, vec2 uv) {
    int item=int(uv.x+.5);
    vec3 n=normalize(normal);
    float harmony=fract(param[3].w), dusk=mod(floor(param[3].w),10.);
    if(item==19) return vec4(sky(-n,harmony,dusk),1.);
    float away=distance(p,param[3].xyz);
    if(item==M_FAR || item==M_CROWN) {
        // The distant relief leaves room for the blocks near the player.
        vec2 gap=abs(p.xz-param[3].xz);
        if(max(gap.x,gap.y)<floor(param[3].w*.1)*16.-2.) discard;
    }
    if(item==M_TUFTS) {
        float across=p.x*13.;
        if(fract(p.y)>.15+.45*hash2(vec2(floor(across),floor(p.z)+31.*floor(p.y))) || abs(fract(across)-.5)>.42-fract(p.y)*.5) discard;
    }
    bool top=abs(n.y)>.5;
    vec2 cell=top?p.xz:(abs(n.x)>.5?p.zy:p.xy);
    float coarse=soft(cell*.45);
    float fine=QUALITY>0 && away<34.?valueNoise(cell*9.):.5;
    float edge=min(min(fract(cell.x),1.-fract(cell.x)),min(fract(cell.y),1.-fract(cell.y)));
    float joint=smoothstep(0.,.06,edge);
    vec3 color=vec3(.5);
    float glowing=0.;
    bool ground=item==M_FAR || item==M_BARK || item>=M_LAND && item<M_LAND+10;
    if(item==M_FAR) color=land(closest(p.xz),p.xz,p.y,n.y<.80?1.:0.,coarse,fine,harmony);
    else if(item>=M_LAND && item<M_LAND+10) color=land(item-M_LAND,cell,p.y,top?0.:1.,coarse,fine,harmony);
    else if(item==M_BARK || item==M_TRUNK) {
        float grain=valueNoise(vec2(cell.x*3.1+cell.y*.4,cell.y*.55));
        color=mix(vec3(.22,.15,.11),vec3(.50,.38,.27),grain*.75+fine*.25);
        if(top && item==M_BARK) color=mix(color,vec3(.26,.42,.24),.6*smoothstep(.45,.7,coarse));
    } else if(item==M_ROAD) {
        vec2 slab=abs(fract(cell*vec2(.5,.5)+.25*step(1.,mod(cell.y,2.)))-.5);
        color=mix(vec3(.50,.45,.36),vec3(.74,.68,.55),coarse)*(.80+.2*smoothstep(.5,.44,max(slab.x,slab.y)))*(.9+.2*fine);
    } else if(item==M_HULL || item==M_ROCK) {
        float row=floor(cell.y*2.);
        vec2 brick=vec2(fract(cell.x+.5*mod(row,2.)),fract(cell.y*2.));
        float gap=min(min(brick.x,1.-brick.x),min(brick.y,1.-brick.y)*.5);
        color=mix(vec3(.62,.60,.54),vec3(.88,.85,.76),coarse*.7+fine*.3)*(.72+.28*(top?joint:smoothstep(0.,.05,gap)));
    } else if(item==M_DARK || item==M_CHAR) color=mix(vec3(.10,.09,.10),vec3(.27,.23,.24),coarse*.6+fine*.4)*(.7+.3*joint);
    else if(item==M_FRAME) {
        float grain=valueNoise(vec2(cell.x*1.1,cell.y*7.));
        color=mix(vec3(.24,.15,.09),vec3(.47,.31,.18),grain)*(.72+.28*joint);
    } else if(item==M_BRONZE) color=mix(vec3(.46,.30,.14),vec3(.86,.64,.34),coarse*.6+fine*.4)*(.76+.24*joint);
    else if(item==M_BLUE) { color=mix(vec3(.10,.22,.42),vec3(.20,.42,.66),coarse)*(.72+.28*joint);
        if(edge>.42) color=vec3(.92,.78,.42); }
    else if(item==M_GLASS) {
        // Stained glass between lead bars.
        vec2 pane=floor(cell*2.);
        float lead=min(min(fract(cell.x*2.),1.-fract(cell.x*2.)),min(fract(cell.y*2.),1.-fract(cell.y*2.)));
        if(lead>.07) opacity=hash2(pane+3.)>.62?.2:.6;
        color=lead<=.07?vec3(.24,.21,.20):mix(vec3(.96,.74,.30),mix(vec3(.30,.70,.78),vec3(.86,.38,.30),step(.6,hash2(pane))),
                                              step(.35,hash2(pane+9.)));
        glowing=lead<=.07?0.:.35;
    } else if(item==M_RELIC) {
        float line=step(.86,fract(cell.x*.5+floor(cell.y)*.37))+step(.93,fract(cell.y));
        color=mix(vec3(.27,.27,.29),vec3(.47,.46,.46),coarse)*(.75+.25*joint);
        if(line>.5) { color=vec3(.98,.80,.42); glowing=.3; }
    } else if(item==M_PAD) {
        vec2 slab=abs(fract(cell)-.5);
        color=mix(vec3(.50,.48,.44),vec3(.72,.69,.62),coarse)*(.78+.22*smoothstep(.5,.45,max(slab.x,slab.y)))*(.92+.16*fine);
    } else if(item==M_SOLAR) {
        vec2 star=fract(cell*2.)-.5;
        color=mix(vec3(.08,.12,.30),vec3(.17,.24,.50),coarse)*(.75+.25*joint);
        if(abs(star.x)+abs(star.y)<.12) { color=vec3(.96,.82,.48); glowing=.25; }
    } else if(item==M_CONSOLE) {
        color=mix(vec3(.42,.40,.38),vec3(.62,.60,.55),coarse)*(.74+.26*joint);
        float ring=abs(length(fract(cell)-.5)-.28);
        if(edge>.06 && (ring<.035 || max(abs(fract(cell.x)-.5),abs(fract(cell.y)-.5))<.07)) { color=vec3(.98,.80,.42); glowing=.25; }
    } else if(item==M_LAVA || item==M_EMBER) {
        float flow=soft(cell*.9+vec2(param[0].w*.05,-param[0].w*.03));
        color=mix(vec3(.24,.05,.03),mix(vec3(.95,.30,.05),vec3(1.,.80,.28),smoothstep(.5,.75,flow)),smoothstep(.34,.48,flow));
        if(item==M_LAVA) color=mix(color,vec3(.24,.17,.16)*(.8+.4*flow),.85*restored(2,harmony));
        glowing=item==M_LAVA?.75*(1.-restored(2,harmony)):.6;
    } else if(item==M_QUARTZ) { color=mix(vec3(.86,.72,.52),vec3(1.,.96,.86),fract(p.y*.7+coarse)); glowing=.18; }
    else if(item==M_VIOLET) { color=mix(vec3(.22,.12,.45),vec3(.62,.44,.96),fract(p.y*.6+coarse)); glowing=.18; }
    else if(item==M_ORE) color=mix(vec3(.30,.32,.36),vec3(.86,.44,.22),smoothstep(.45,.6,soft(cell*3.1)));
    else if(item==M_SILICA) color=mix(vec3(.62,.60,.56),vec3(.93,.91,.84),fine);
    else if(item==M_SOIL || item==M_HUMUS) {
        color=mix(vec3(.22,.15,.09),vec3(.44,.32,.20),(.5+.5*sin(p.x*12.566))*.5+fine*.5);
        if(item==M_HUMUS) color=mix(color,vec3(.24,.36,.14),.5);
    } else if(item==M_TUFTS) {
        int index=int(uv.y+.5);
        vec3 tip=index==5?vec3(.42,.36,.70):index==0?vec3(.72,.66,.34):index==3?vec3(.78,.88,.74):
            index==2?vec3(.58,.38,.24):index==1?vec3(.44,.70,.40):index==4?vec3(.84,.78,.42):index==8?vec3(.50,.60,.66):vec3(.56,.72,.30);
        if(index==9) tip=mix(vec3(.66,.60,.44),vec3(.60,.82,.40),restored(9,harmony));
        tip=mix(mix(vec3(dot(tip,vec3(.33))),tip,.6)*.9,tip,restored(index,harmony));
        color=mix(tip*.4,tip,clamp(fract(p.y)*1.8,0.,1.));
        if(index!=2 && index!=6) color=mix(color,blossom(p,color,vec3(.96,.86,.52),vec3(.74,.62,.96)),restored(index,harmony));
    } else if(item==M_CROWN) {
        int index=int(uv.y+.5);
        vec3 leaf=index==5?vec3(.24,.19,.42):index==2?vec3(.20,.15,.14):index==3||index==4?vec3(.62,.72,.44):vec3(.20,.40,.20);
        color=leaf*(.75+.5*coarse);
    } else if(item==M_CANOPY || item==M_LEAF) color=mix(vec3(.09,.25,.12),vec3(.36,.60,.24),coarse*.5+fine*.5)*(.82+.25*n.y);
    else if(item==M_DUSKLEAF) { color=mix(vec3(.13,.10,.28),vec3(.40,.32,.66),coarse*.5+fine*.5)*(.82+.25*n.y);
        if(away<60. && hash2(floor(cell*5.))>.95) { color=vec3(.70,.86,1.); glowing=.4; } }
    else if(item==M_PALELEAF) color=mix(vec3(.50,.58,.34),vec3(.90,.92,.62),coarse*.5+fine*.5)*(.86+.2*n.y);
    else if(item==M_CROP) color=mix(vec3(.16,.34,.10),vec3(.52,.72,.24),fine);
    else if(item==M_BULB) { color=mix(vec3(.84,.36,.16),vec3(1.,.72,.34),fine); glowing=.15; }
    else if(item==M_PIPE) color=mix(vec3(.10,.44,.56),vec3(.26,.74,.80),coarse);
    else if(item==M_GREEN) { color=vec3(.40,.88,.42); glowing=.4; }
    else if(item==M_RED) { color=vec3(.98,.32,.12); glowing=.35; }
    else if(item==M_CLOTHING) color=mix(vec3(.80,.78,.70),vec3(.95,.93,.86),fine);
    else if(item==M_BELT) color=vec3(.30,.24,.19);
    else if(item==M_FLUID || item==4) {
        vec2 flow=cell*3.+vec2(param[0].w*.35,param[0].w*.2);
        color=mix(vec3(.05,.36,.42),vec3(.42,.84,.84),soft(flow));
        float slant=1.-abs(normalize(p-param[3].xyz-vec3(0.,1.6,0.)).y);
        opacity=mix(.58,.96,slant*slant*slant);
    } else if(item>=M_ESSENCE && item<M_ESSENCE+10) {
        color=ESSENCES[item-M_ESSENCE]*(.86+.2*soft(cell*3.+param[0].w*.4)); glowing=.62; }
    else if(item==9 || item==5) { color=vec3(1.,.82,.36); glowing=.38; }
    else if(item==2 || item==6) color=vec3(.54,.56,.58);
    else if(item==3) color=vec3(.30,.20,.14);
    else if(item==16) color=vec3(.24,.42,.44);
    else if(item==17) color=vec3(.72,.50,.36);
    else if(item==18) color=vec3(.88,.84,.70);
    float sun=max(dot(n,normalize(vec3(-.55,.86,-.42))),0.)*(.32+.68*sunlight());
    float corner=1.-.17*clamp(uv.y,0.,3.);
    if(item==M_TUFTS || item==M_CROWN) corner=1.;
    float whole=smoothstep(.05,.98,harmony);
    vec3 ambient=mix(vec3(.46,.56,.62),vec3(.55,.64,.68),whole)*(.84+.20*n.y)*(1.-.02*dusk);
    vec3 beam=mix(vec3(.58,.50,.38),vec3(.74,.64,.46),whole)*(1.-.07*dusk);
    vec3 warm=vec3(.22,.08,.02)*max(dot(n,normalize(vec3(.62,.10,-.76))),0.);
    vec3 lit=color*(ambient+beam*sun+warm)*corner;
    color=mix(lit,color*1.22,glowing);
    vec3 air=mist(harmony,dusk);
    color=mix(color,air,pow(smoothstep(40.,430.,away),.7)*.82);
    // The feet of the cliffs vanish in the mist of the abyss.
    if(ground && p.y>10.) color=mix(color,air*(.92+.12*soft(p.xz*.05+param[0].w*.01)),smoothstep(55.,30.,p.y));
    return vec4(color,1.);
}
"""), (TUFTS,), (CANOPY, realms.DUSKLEAF, realms.PALELEAF), (CROP,),
                      clear=(FAR, CROWN, GLASS))
