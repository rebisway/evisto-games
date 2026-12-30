"""The titan seen from outside: its body, its head and the walk of its four legs. It looks at -z."""

import math

from .finale import ease
from .voxels import FLUID

LINK = 13.                   # length of a thigh and of a shin
STAND, CROUCH = 25., 9.      # height of the hips over the feet
HIPS = ((-21., -20.), (21., -20.), (-21., 20.), (21., 20.))
STRIDE, LIFT = 9., 5.
HEAD = (0., -5., -29.)


def leg(height, ahead):
    """Angles of the thigh and of the shin for a foot `ahead` of its hip."""
    reach = min(2*LINK-.01, math.hypot(height, ahead))
    way, bend = math.atan2(ahead, height), math.acos(reach/(2*LINK))
    return way+bend, way-bend


def step(phase):
    """Place of a foot during a stride: ahead of its hip, then its height."""
    phase %= 1.
    if phase < .7:                       # on the ground, it goes back with the land
        return STRIDE*(.5-phase/.7), 0.
    share = (phase-.7)/.3
    return STRIDE*(ease(share)-.5), LIFT*math.sin(math.pi*share)


def titan(brush, at, height=STAND, pace=None, eyes=1., scale=1., turn=0., cascades=0.):
    """`at` is the middle of its back, `height` the one of its hips, `pace` its strides since the start or None."""
    sway = 0. if pace is None else .25*math.sin(pace*math.tau*2)
    sn, cs = math.sin(turn*math.tau), math.cos(turn*math.tau)

    def place(x, y, z):
        return at[0]+(x*cs+z*sn)*scale, at[1]+(y+sway)*scale, at[2]+(z*cs-x*sn)*scale

    for name in ("titan back", "titan hull"):
        brush.add(name, place(0, 0, 0), scale, (turn, 0, 0))
    brush.add(f"titan head{round(max(0., min(1., eyes))*4)}", place(HEAD[0], HEAD[1]+.4*sway, HEAD[2]), scale, (turn, 0, 0))
    for index, (x, z) in enumerate(HIPS):
        ahead, lift = (0., 0.) if pace is None else step(pace+(0., .5, .75, .25)[index])
        thigh, shin = leg(height-lift, -ahead)
        hip = place(x, -7., z)
        knee = place(x, -7.-LINK*math.cos(thigh), z+LINK*math.sin(thigh))
        ankle = place(x, -7.-LINK*(math.cos(thigh)+math.cos(shin)), z+LINK*(math.sin(thigh)+math.sin(shin)))
        brush.add("titan thigh", hip, scale, (turn, -thigh/math.tau, 0))
        brush.add("titan shin", knee, scale, (turn, -shin/math.tau, 0))
        brush.add("titan foot", ankle, scale, (turn, 0, 0))
    if cascades > 0:
        for index in range(14):
            angle = math.tau*(index+.3)/14
            a, b = math.sin(angle), math.cos(angle)
            a, b = math.copysign(abs(a)**.72, a)*31.4, math.copysign(abs(b)**.72, b)*31.4
            long = (7+3*math.sin(index*2.1))*cascades
            for part in range(4):
                fall = (brush.clock*.7+part/4+index*.13) % 1.
                brush.shapes(("cascade",), lambda: (((0, 0, 0), (.7, 2.6, .5), FLUID), ((.5, .7, .1), (.3, 1.6, .3), FLUID)),
                             place(a, -.6-long*fall, b), scale*(1-.5*fall))
