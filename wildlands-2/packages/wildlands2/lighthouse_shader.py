"""Sky, light and materials of the world without a day, from its long night to its first morning.

params[3]: position of the player from the origin of the model, then hour (fraction: night under .2, dawn around .4, day above .8)
+ darkness of the place (units, 0 to 9) + rings of chunks which hide the distant relief (tens).
The fraction of uv.x is the light received from the lamps, up to .44: see Nightland.enlighten.
"""

from . import lighthouse
from .hotbar import tool_shader
from .orma_shader import MATERIALS, NOISE
from .voxels import CANOPY, CROP, CROWN, FAR, GLASS, TUFTS
from .wind import windy

OWN = "".join(f"const int M_{name}={getattr(lighthouse, name)};\n" for name in
              ("TURF", "STONE", "CRAG", "SNOW", "LAKE", "BEAM", "PLASTER", "TILE", "PANE", "LANTERN", "CRYSTAL", "WHITE", "SCARLET",
               "GILT", "THORN", "SLATE"))

LIGHTHOUSE_SHADER = windy(tool_shader(MATERIALS+OWN+NOISE+"""
const vec3 SUN=vec3(-.7947,0.,-.6070);
float soft(vec2 p) { return QUALITY==0?valueNoise(p): .62*valueNoise(p)+.38*valueNoise(p*2.7+7.); }
float dayness(float hour) { return smoothstep(.36,.82,hour); }
float dawn(float hour) { return smoothstep(.16,.42,hour)*(1.-.75*smoothstep(.55,.9,hour)); }
vec3 haze(float hour) {
    vec3 color=mix(vec3(.27,.27,.47),vec3(.72,.83,.90),dayness(hour));
    return mix(color,vec3(.96,.66,.50),.62*dawn(hour));
}
// Height of the far mountains: tall and jagged, higher towards the east.
float crest(vec2 way, float kind) {
    way=normalize(way+1e-5);
    float a=valueNoise(way*5.7+kind*7.3), b=valueNoise(way*19.+kind*3.1), c=valueNoise(way*57.+kind);
    return .025+.12*a*a+.055*b*a+.014*c;
}
vec3 sky(vec3 d, float hour) {
    float up=max(d.y,0.), day=dayness(hour), rose=dawn(hour), clock=param[0].w;
    vec3 low=haze(hour);
    vec3 high=mix(vec3(.075,.07,.21),vec3(.16,.40,.72),day);
    high=mix(high,vec3(.30,.26,.52),.45*rose);
    vec3 color=mix(low,high,pow(up,.5));
    // The dawn is warmer on the side of the sun.
    float side=.5+.5*dot(normalize(vec2(d.x,d.z)+1e-4),SUN.xz);
    color=mix(color,vec3(1.,.70,.42),rose*.75*pow(side,3.)*exp(-up*4.2));
    color=mix(color,vec3(.72,.44,.62),rose*.35*side*smoothstep(.05,.3,up)*exp(-up*2.4));
    float night=1.-smoothstep(.15,.50,hour);
    if(night>0.) {
        vec2 grid=d.xz/(.35+up)*46.;
        float star=hash2(floor(grid)), size=.42-.16*step(.985,star);
        color+=vec3(.86,.88,1.)*step(.970,star)*smoothstep(size,.06,length(fract(grid)-.5))*smoothstep(.03,.25,up)
               *(.70+.30*sin(clock*1.3+star*900.))*night;
        // A pale river of stars across the sky.
        float river=exp(-pow(dot(d,normalize(vec3(.62,.28,-.73)))*4.2,2.));
        color+=vec3(.16,.13,.26)*river*(.35+.9*soft(d.xz/(.4+up)*3.1))*night*smoothstep(0.,.3,up);
        vec3 moon=normalize(vec3(-.4984,.62,-.3806));
        float near=dot(d,moon);
        vec2 spot=vec2(dot(d,normalize(cross(moon,vec3(0.,1.,0.)))),d.y-moon.y)*30.;
        vec3 disc=mix(vec3(.90,.90,.98),vec3(.66,.67,.82),smoothstep(.45,.7,valueNoise(spot+4.)));
        color=mix(color,disc,smoothstep(.99815,.99845,near)*night);
        color+=vec3(.30,.32,.52)*(pow(max(near,0.),70.)*.75+pow(max(near,0.),9.)*.30)*night;
    }
    // The sun climbs from behind the mountains.
    float rise=mix(-.10,.62,smoothstep(.34,1.,hour));
    vec3 sun=normalize(SUN+vec3(0.,rise,0.));
    float glow=max(dot(d,sun),0.), born=smoothstep(.30,.42,hour);
    color+=mix(vec3(1.,.58,.24),vec3(1.,.90,.66),day)*born*(1.6*smoothstep(.9975,.9986,glow)+.42*pow(glow,40.)+.22*pow(glow,5.));
    // Long clouds, violet then gold.
    if(up>.01) {
        vec2 drift=d.xz/(d.y+.18);
        float cloud=soft(drift*vec2(.6,1.1)+vec2(clock*.004,3.))*.7+.3*soft(drift*2.3-vec2(clock*.007,0.));
        vec3 lit=mix(mix(vec3(.30,.26,.46),vec3(.98,.97,.94),day),vec3(1.,.66,.52),.75*rose*(.35+.65*side));
        color=mix(color,lit,smoothstep(.54,.86,cloud)*.62*smoothstep(.02,.22,d.y));
    }
    float far=crest(d.xz,1.)*(1.+.5*smoothstep(-.4,.8,d.x)), close=.5*crest(d.xz,4.);
    vec3 rock=mix(vec3(.22,.21,.38),vec3(.42,.52,.66),day);
    vec3 snow=mix(vec3(.52,.54,.76),vec3(.97,.97,.98),day);
    snow=mix(snow,vec3(1.,.72,.62),.6*rose);
    float white=smoothstep(.45,.80,d.y/far+.22*valueNoise(normalize(d.xz+1e-5)*78.+d.y*60.));
    color=mix(color,mix(low,mix(rock,snow,white),.72),1.-smoothstep(far-.003,far+.001,d.y));
    color=mix(color,mix(low,mix(vec3(.12,.15,.27),vec3(.26,.42,.38),day),.68),1.-smoothstep(close-.003,close+.001,d.y));
    float sea=smoothstep(.0,-.12,d.y);
    return mix(color,low,sea);
}
vec4 shade(vec3 p, vec3 normal, vec2 uv) {
    int item=int(uv.x+.5);
    vec3 n=normalize(normal);
    float hour=fract(param[3].w), shut=.1*mod(floor(param[3].w),10.);
    if(item==19) return vec4(sky(-n,hour),1.);
    float day=dayness(hour), rose=dawn(hour);
    float away=distance(p,param[3].xyz);
    float clock=param[0].w;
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
    vec3 grass=mix(vec3(.19,.36,.16),vec3(.46,.62,.26),coarse*.7+fine*.3);
    vec3 rock=mix(vec3(.38,.38,.44),vec3(.62,.61,.64),coarse*.7+fine*.3);
    vec3 color=vec3(.5);
    float glowing=0., lamp=clamp((uv.x-float(item))/.44,0.,1.);
    if(item==M_LAKE || item==M_FAR && p.y<60.2 && n.y>.9) {
        vec3 view=normalize(p-param[3].xyz-vec3(0.,1.6,0.));
        vec2 wave=vec2(soft(p.xz*.55+clock*vec2(.16,.11)),soft(p.zx*.60-clock*vec2(.12,.15)))-.5;
        vec3 back=normalize(vec3(view.x+wave.x*.16,max(.03,-view.y)+.02,view.z+wave.y*.16));
        float slant=pow(1.-min(1.,abs(view.y)),2.);
        color=mix(mix(vec3(.07,.11,.24),vec3(.08,.34,.46),day),sky(back,hour),.30+.55*slant);
        color+=vec3(1.,.72,.36)*lamp*(.35+.9*smoothstep(.1,.3,wave.x+wave.y));
        color=mix(color,haze(hour),pow(smoothstep(60.,430.,away),.8)*.55);
        return vec4(color,1.);
    }
    if(item==M_FAR) color=mix(n.y<.80?rock*.85:grass,vec3(.84,.86,.92),smoothstep(86.,122.,p.y+26.*(valueNoise(p.xz*.05+p.y*.03)-.5)));
    else if(item==M_TURF) color=top?grass:mix(mix(vec3(.25,.21,.16),vec3(.42,.35,.25),coarse),grass*.86,smoothstep(.34,.60,fract(p.y)+.22*fine));
    else if(item==M_CRAG) color=rock*(.90+.12*sin(p.y*2.1+coarse*4.));
    else if(item==M_SNOW) color=mix(vec3(.80,.84,.92),vec3(.98,.98,1.),coarse);
    else if(item==M_STONE || item==M_PAD || item==M_SLATE) {
        float row=floor(cell.y*2.);
        vec2 brick=vec2(fract(cell.x+.5*mod(row,2.)),fract(cell.y*2.));
        float gap=min(min(brick.x,1.-brick.x),min(brick.y,1.-brick.y)*.5);
        vec3 dark=item==M_SLATE?vec3(.27,.29,.38):item==M_PAD?vec3(.48,.46,.45):vec3(.40,.39,.41);
        vec3 pale=item==M_SLATE?vec3(.44,.47,.58):item==M_PAD?vec3(.72,.69,.65):vec3(.66,.64,.62);
        color=mix(dark,pale,.55*coarse+.45*hash2(vec2(floor(cell.x+.5*mod(row,2.)),row)));
        color*=(away<70.?mix(.70,1.,smoothstep(.0,.06,gap)):.94)*(.9+.2*fine);
    }
    else if(item==M_ROAD) {
        vec2 slab=abs(fract(cell*vec2(.5,1.)+vec2(.5*mod(floor(cell.y),2.),0.))-.5);
        color=mix(vec3(.56,.52,.48),vec3(.80,.76,.68),coarse)*(.80+.20*smoothstep(.5,.44,max(slab.x,slab.y)))*(.9+.2*fine);
    }
    else if(item==M_BEAM || item==M_TRUNK) {
        float grain=valueNoise(vec2(cell.x*1.1,cell.y*7.));
        color=mix(vec3(.30,.19,.12),vec3(.56,.38,.24),grain*.75+fine*.25)*(.78+.22*joint);
    }
    else if(item==M_PLASTER) color=mix(vec3(.80,.72,.60),vec3(.95,.89,.77),coarse*.7+fine*.3);
    else if(item==M_TILE) {
        float row=floor(cell.y*4.);
        float round_=abs(fract(cell.x*3.+.5*mod(row,2.))-.5);
        color=mix(vec3(.50,.24,.18),vec3(.80,.44,.30),.5*coarse+.5*hash2(vec2(floor(cell.x*3.+.5*mod(row,2.)),row)));
        color*=away<60.?.72+.28*smoothstep(.0,.3,fract(cell.y*4.)-.4*round_):.9;
    }
    else if(item==M_PANE) {
        vec2 bar=abs(fract(cell*2.)-.5);
        bool lead=max(bar.x,bar.y)>.43;
        color=lead?vec3(.26,.18,.12):mix(mix(vec3(1.,.66,.28),vec3(1.,.86,.52),fract(cell.y)),vec3(.62,.78,.86),.7*day);
        glowing=lead?0.:.95-.55*day;
    }
    else if(item==M_LANTERN) { color=mix(vec3(1.,.70,.32),vec3(1.,.93,.70),smoothstep(.5,.0,length(fract(cell)-.5))); glowing=1.-.35*day; }
    else if(item==M_CRYSTAL) {
        float facet=hash2(floor(cell*3.+coarse*2.));
        color=mix(vec3(.60,.74,.96),vec3(.95,.98,1.),facet); glowing=.72-.3*day;
    }
    else if(item==M_WHITE) color=mix(vec3(.80,.80,.84),vec3(.97,.96,.94),coarse*.7+fine*.3)*(.90+.10*joint);
    else if(item==M_SCARLET || item==M_RED) color=mix(vec3(.62,.13,.13),vec3(.88,.26,.20),coarse*.7+fine*.3)*(.90+.10*joint);
    else if(item==M_GILT || item==M_BRONZE) { color=mix(vec3(.62,.43,.16),vec3(1.,.80,.40),coarse*.6+fine*.4); glowing=.12; }
    else if(item==M_THORN) color=mix(vec3(.12,.22,.18),vec3(.28,.40,.26),fine*.6+coarse*.4)*(.75+.25*joint);
    else if(item==M_HULL) color=mix(vec3(.72,.66,.56),vec3(.94,.90,.80),coarse*.7+fine*.3)*(.84+.16*joint);
    else if(item==M_FRAME || item==M_BELT) color=mix(vec3(.24,.25,.32),vec3(.44,.46,.54),coarse*.7+fine*.3);
    else if(item==M_DARK) color=mix(vec3(.10,.09,.16),vec3(.22,.20,.32),coarse);
    else if(item==M_BLUE) color=mix(vec3(.18,.30,.56),vec3(.32,.50,.76),coarse);
    else if(item==M_PIPE) color=mix(vec3(.62,.34,.18),vec3(.92,.60,.36),coarse);
    else if(item==M_GLASS) {
        float bar=min(min(fract(cell.x),1.-fract(cell.x)),min(fract(cell.y),1.-fract(cell.y)));
        if(bar>.07) opacity=.30;
        color=bar<=.07?vec3(.46,.40,.34):mix(vec3(.62,.74,.94),vec3(.76,.92,.94),day);
        glowing=bar<=.07?0.:.35;
    }
    else if(item==M_CONSOLE) {
        color=mix(vec3(.36,.25,.17),vec3(.54,.39,.25),coarse)*(.78+.22*joint);
        float ring=length(fract(cell)-.5);
        if(edge>.05 && ring<.34) { color=ring>.27?vec3(1.,.78,.36):vec3(.28,.30,.52); glowing=ring>.27?.5:.25; }
    }
    else if(item==M_RELIC || item==M_SOLAR) { color=mix(vec3(.20,.56,.72),vec3(.46,.88,.94),coarse); glowing=.4; }
    else if(item==M_VIOLET) { color=mix(vec3(.42,.28,.78),vec3(.76,.60,1.),fract(p.y*.6+coarse)); glowing=.55-.3*day; }
    else if(item==M_SILICA) color=mix(vec3(.70,.72,.80),vec3(.95,.95,.97),fine);
    else if(item==M_ORE) color=mix(rock,vec3(.70,.80,.98),smoothstep(.45,.6,soft(cell*3.1)));
    else if(item==M_SOIL || item==M_HUMUS) color=mix(vec3(.24,.17,.12),vec3(.46,.34,.23),(.5+.5*sin(p.x*12.566))*.5+fine*.5);
    else if(item==M_TUFTS) {
        vec3 tip=mix(vec3(.34,.52,.34),vec3(.60,.76,.34),day);
        color=mix(tip*.45,tip,clamp(fract(p.y)*1.8,0.,1.));
        // Flowers of the night shine, those of the day open with the sun.
        vec3 plain=color;
        color=blossom(p,color,mix(vec3(.42,.86,1.),vec3(.98,.56,.38),day),mix(vec3(.78,.60,1.),vec3(1.,.90,.46),day));
        glowing=distance(plain,color)>.02?.65*(1.-day):0.;
    }
    else if(item==M_CROWN) { color=mix(vec3(.13,.27,.18),vec3(.26,.44,.24),coarse); if(uv.y>.5) color=mix(color,vec3(.30,.56,.66),.5*(1.-day)); }
    else if(item==M_CANOPY || item==M_LEAF) color=mix(vec3(.11,.27,.16),vec3(.36,.55,.26),coarse*.5+fine*.5)*(.82+.25*n.y);
    else if(item==M_CROP) color=mix(vec3(.20,.36,.18),vec3(.52,.68,.30),fine);
    else if(item==M_BULB) { color=mix(vec3(.30,.82,.86),vec3(.70,1.,.94),.5+.5*sin(clock*.8+p.x+p.z)); color=mix(color,vec3(.95,.72,.42),.6*day); glowing=.85-.6*day; }
    else if(item==M_GREEN) { color=vec3(.46,.92,.56); glowing=.5; }
    else if(item==M_CLOTHING) color=mix(vec3(.86,.84,.80),vec3(.97,.95,.91),fine);
    else if(item==M_FLUID || item==4) {
        float wave=soft(cell*2.2+vec2(clock*.3,-clock*.5));
        color=mix(mix(vec3(.12,.20,.42),vec3(.12,.46,.56),day),mix(vec3(.42,.50,.78),vec3(.55,.86,.88),day),wave);
        glowing=.3;
        float slant=1.-abs(normalize(p-param[3].xyz-vec3(0.,1.6,0.)).y);
        opacity=mix(.62,.96,slant*slant*slant);
    }
    else if(item==9 || item==5) { color=vec3(1.,.82,.40); glowing=.72-.3*day; }
    else if(item==2 || item==6) color=vec3(.58,.58,.62);
    else if(item==3) color=vec3(.36,.25,.17);
    else if(item==16) color=vec3(.44,.28,.18);
    else if(item==17) color=vec3(.76,.54,.40);
    else if(item==18) color=vec3(.32,.38,.46);
    else if(item==23) color=vec3(.93,.92,.88);
    else if(item==24) color=vec3(.20,.21,.26);
    else if(item==25) color=vec3(.93,.55,.16);
    float straight=max(dot(n,normalize(vec3(-.4984,.7793,-.3806))),0.);
    float corner=item==M_TUFTS || item==M_CROWN?1.:1.-.15*clamp(uv.y,0.,3.);
    // Under the ground neither the moon nor the sun.
    float open_=1.-smoothstep(.2,.5,shut);
    vec3 ambient=mix(vec3(.46,.48,.70),vec3(.60,.68,.76),day);
    ambient=mix(ambient,vec3(.74,.56,.58),.45*rose);
    ambient=mix(vec3(.38,.38,.52),ambient,open_)*(.86+.20*n.y)*(1.-.18*min(shut,.4));
    vec3 beam=mix(vec3(.28,.31,.48),vec3(.62,.54,.40),day);
    beam=mix(beam,vec3(.72,.44,.26),.6*rose)*open_;
    vec3 light=ambient+beam*straight*(.32+.68*sunlight());
    // Lamps, then the lantern in the hand of the player.
    float hand=(1.-smoothstep(1.5,12.,away))*(.45+.10*sin(clock*2.1)*sin(clock*3.7));
    light+=vec3(1.05,.66,.32)*(lamp*(1.-.55*day)+hand*(1.-.9*day)*(.55+.45*open_-.10*(1.-open_)));
    vec3 lit=color*light*corner;
    color=mix(lit,color*1.12,glowing);
    float veil=pow(smoothstep(40.,430.,away),.75)*.80*open_;
    color=mix(color,haze(hour),veil*(1.-.75*glowing));
    return vec4(color,1.);
}
"""), (TUFTS,), (CANOPY,), (CROP,), clear=(FAR, CROWN, GLASS, lighthouse.LAKE))
