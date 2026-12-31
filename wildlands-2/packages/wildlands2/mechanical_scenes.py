"""Moving machines, closing scenes and finale of the fifth campaign."""

import math

from . import railway
from .building import FLOOR
from .finale import ease, mix, offset
from .line import RIDES, stage
from .mechanical import (CANAL, CELLAR, FACTORY, HEART, JOINT, JUNCTION, POWER, ROBOTS, SCHOOL, SEAM, SITES, STEAM, VEIN, WORKSHOP)
from .mechanical_puzzles import beam, elevator, walking
from .orma_scenes import caption
from .staging import film, salute, walk, wave
from .titan import CROUCH, STAND, titan
from .voxels import CLOTHING, FLUID, FRAME, GREEN, GROUND

FINALE, SALUTE = 70., 4.5
OUTSIDE = (0., 600., 0.)     # where the titan is seen whole, far from its own land
CLOSINGS = (
    ("What was asleep only needed to be wound up", WORKSHOP, (
        (4., ((9, 2.4, 2), (7, 2.2, -1)), ((3, 2, -11), (3, 2.6, -11)), 58),
        (9.5, ((8, 2.8, 0), (6.4, 2.6, -4)), ((3, 2.2, -11), (3.5, 2.2, -14)), 64))),
    ("The river works for you", CANAL, (
        (4., ((3, 3., 17), (1, 2.6, 15)), ((-6, 2, 9), (-6, 2.4, 9)), 60),
        (9.5, ((9, 9, 24), (1, 6, 25)), ((-4, 1, 9), (-5, 1.4, 9)), 62))),
    ("The whistle calls the whole valley", STEAM, (
        (4., ((3, 3., 7), (1.6, 2.6, 8)), ((0, 2, 21), (2, 2, 21)), 62),
        (9.5, ((-16, 9, 6), (-2, 6, 4)), ((3, 2, 21), (24, 2, 19)), 62))),
    ("The town finds its evening again", POWER, (
        (4., ((3, 2.6, 5), (1, 2.6, 1)), ((1, 3, -10), (1, 3.4, -14)), 62),
        (9.5, ((14, 9, 22), (2, 15, 27)), ((-6, 2, -4), (-6, 2, -6)), 64))),
    ("A door opens, and nobody pushed it", SCHOOL, (
        (4., ((-13, 5, 11), (-9, 4, 9)), ((2, 1.4, -1), (3, 1.4, -1)), 60),
        (9.5, ((12, 3., 3), (10.5, 2.4, -5)), ((7, 1.6, -9), (7.5, 2., -14)), 62))),
    ("Ten parts, and nobody runs", FACTORY, (
        (4.5, ((-7, 3., -21), (4, 2.6, -21)), ((-2, 1, -15), (10, 1, -13)), 62),
        (9.5, ((14, 12, 9), (3, 15, 14)), ((-3, 0, -4), (-3, 0, -8)), 62))),
    ("Every road crosses here", JUNCTION, (
        (4.5, ((-30, 14, 6), (-26, 17, 14)), ((-16, 6, -3), (-10, 4, -6)), 62),
        (10., ((-10, 30, 30), (20, 34, 34)), ((-4, 0, -4), (4, 2, 0)), 64))),
    ("They salute, then go back to work", ROBOTS, (
        (5., ((4, 2., 8), (3, 1.8, 6)), ((9, 1.4, 1), (9, 1.6, 1)), 58),
        (9.5, ((-3, 6, 9), (4, 5, 13)), ((10, 1, 3), (12, 1, 6)), 62))),
    ("The mountain has shoulders", JOINT, (
        (4., ((4.4, 2.8, 5.4), (2.4, 2.6, 6.4)), ((-20, 5, -3), (-20, 6, -3)), 60),
        (12., ((20, 7, -8), (26, 14, -14)), ((2, 13, 16), (2, 14, 16)), 66))),
)
CAPTIONS = ((12, "The heart remembers its first beat"), (28, "Everything you have mended starts together"),
            (48, "This was never a mountain"), (63, "It opens its eyes, and takes a step"),
            (FINALE, "Navigation system operational. Destination unknown."))
# Path of the flight over the works: end, eyes, focuses.
FLIGHT = ((17., ((560, 92, 420), (520, 84, 420)), ((520, 62, 390), (500, 62, 380))),
          (22.5, ((470, 96, 520), (424, 90, 545)), ((424, 62, 505), (410, 62, 500))),
          (28., ((470, 100, 230), (430, 112, 260)), ((440, 62, 160), (330, 62, 170))))
CHIMNEYS = ((WORKSHOP, 12, -20, 11, 0), (CANAL, -16, 10, 9, 1), (STEAM, -20, -18, 13, 2), (POWER, 6, -20, 14, 3), (POWER, -4, -20, 11, 3),
            (FACTORY, 17, -8, 13, 5), (FACTORY, 17, -4, 10, 5), (ROBOTS, -19, 18, 10, 7))
CORE = (HEART[0]+.5, CELLAR+9.5, HEART[1]+1.5)


def at(site, x, y, z):
    """Place at an offset from a site, whose heights start at its ground."""
    return site[0]+x, GROUND+1+y, site[1]+z


def below(x, y, z):
    """Place in the chamber of the heart."""
    return HEART[0]+x, CELLAR+1+y, HEART[1]+z


def beat(clock):
    """The two strokes of a heart, from 0 to 1."""
    share = clock*.67 % 1.
    return math.exp(-((share-.1)/.05)**2)+.7*math.exp(-((share-.3)/.05)**2)


def locomotive(brush, s, engine=True, turned=0., wagons=()):
    """A train whose engine stands at `s` on the circuit, with its wagons behind."""
    x, z, yaw = railway.pose(s)
    brush.add("loco1" if engine else "loco0", (x, FLOOR+.1, z), 1., (yaw/math.tau, 0, 0))
    for away in (-2.4, 0., 1.5, 3.):
        for side in (-1., 1.):
            sn, cs = math.sin(yaw), math.cos(yaw)
            brush.add("loco wheel", (x+sn*away+cs*side, FLOOR+.92, z+cs*away-sn*side), 1., (yaw/math.tau+.25, 0, -turned))
    for index, load in enumerate(wagons):
        a, c, turn = railway.pose(s-7.-5.4*index)
        brush.add(f"wagon{load}", (a, FLOOR+.1, c), 1., (turn/math.tau, 0, 0))
        for away in (-1.4, 1.4):
            for side in (-1., 1.):
                sn, cs = math.sin(turn), math.cos(turn)
                brush.add("loco wheel", (a+sn*away+cs*side, FLOOR+.92, c+cs*away-sn*side), .8, (turn/math.tau+.25, 0, -turned))


def freight(session, clock):
    """Place of the train which goes round alone, ahead of the locomotive of the player."""
    dt = max(0., min(.1, clock-getattr(session, "freight_clock", clock)))
    session.freight_clock = clock
    own = session.world.train
    s = getattr(session, "freight", (own["at"]+railway.LENGTH/2) % railway.LENGTH)
    gap, behind = (s-own["at"]) % railway.LENGTH, (own["at"]-s) % railway.LENGTH
    speed = 0. if behind < 34 else max(8., own["speed"]+3 if gap < 55 else 0.)
    session.freight = (s+speed*dt) % railway.LENGTH
    return session.freight


def cable(brush, share):
    """Cable car: its rope, then its cabin."""
    ride, points = RIDES["cable"], 12
    for index in range(points):
        a, b = (tuple(map(sum, zip(ride.place(part/points), (0, 4.2, 0)))) for part in (index, index+1))
        flat, long = math.hypot(b[0]-a[0], b[2]-a[2]), math.dist(a, b)
        brush.add("rope", mix(a, b, .5), long, (math.atan2(b[0]-a[0], b[2]-a[2])/math.tau, -math.atan2(b[1]-a[1], flat)/math.tau, 0))
    a, b = ride.ends
    brush.add("coach", ride.place(share), 1., (math.atan2(b[0]-a[0], b[2]-a[2])/math.tau, 0, 0))


def chamber(brush, story, clock):
    """The heart, its pistons and its glow."""
    awake = story.over or stage(story, 9, 9)
    force = beat(clock) if awake else .25*beat(clock*.45)
    brush.loop("heartbeat" if awake else "heart asleep", CORE, .9 if awake else .45, 70)
    brush.add("heart core", CORE, 1.15*(1+.05*force), (clock*(.02 if awake else .006) % 1., 0, 0))
    brush.shapes(("heart chain",), lambda: (((0, 0, 0), (.5, 5.6, .5), FRAME), ((0, -2.6, 0), (1.6, .5, 1.6), SEAM)),
                 (CORE[0], CORE[1]+5.6, CORE[2]))
    for index in range(8):
        angle = math.tau*(index+.5)/8
        x, z = 19.6*math.sin(angle), 19.6*math.cos(angle)
        if z < -14 and abs(x) < 9:           # the way of the lift stays free
            continue
        push = .5+.5*math.sin(clock*4.2+index*1.6) if awake else .2 if index % 2 else .7
        brush.add("piston", below(x+.5, 0, z+.5), 1.)
        brush.add("rod", below(x+.5, .6+1.7*push, z+.5), 1.)


def extras(brush, session):
    """Moving parts which show what the player has mended."""
    story, clock = session.world, brush.clock
    x, y, z = brush.position
    index, scene = story.index, session.scene[0] if session.scene else None

    def close(site, reach=100):
        return math.hypot(x-site[0], z-site[1]) < reach

    if y < GROUND-4:
        chamber(brush, story, clock)
        ride = RIDES["heart"]
        brush.add("cage", ride.place(session.cabins["heart"]))
        if stage(story, 9, 6) or story.over:
            for name, (a, c) in (("chart table", (-3, 13)), ("helm", (0, 12)), ("controller", (3, 13)), ("scope", (6, 14))):
                if index > 9 or scene == 9:
                    brush.model(name, below(a, 0, c))
        brush.model("lever", below(0, 0, -7))
        return
    if index >= 9:
        brush.add("cage", RIDES["heart"].place(session.cabins["heart"]))
    if stage(story, 1, 7) and close(CANAL):
        brush.add("saw frame", at(CANAL, 10.5, 0, -4.5))
        brush.add("wheel24", at(CANAL, 10.5, 1.1, -4.5), .34, (.25, 0, clock*.9 % 1.))
    if index == 7 and not stage(story, 7, 7) or scene == 7 or index > 7:
        if close(ROBOTS):
            mended = stage(story, 7, 7)
            walking(brush, at(ROBOTS, 17., 2 if not mended else 0, 1. if not mended else 5.), .4*math.sin(clock*.6) if mended else 2.,
                    None, 3 if mended else 2, 2.2)
    if index > 7 and close(ROBOTS) and scene is None:
        for number in range(3):
            angle = clock*.13+number*2.1
            walking(brush, at(ROBOTS, 2+7*math.sin(angle), 0, 1+7*math.cos(angle)), angle+math.pi/2, clock+number)
    if stage(story, 5, 5) and close(FACTORY):
        brush.add("claw arm", at(FACTORY, -10, 0, -6.5), 1., (.5*ease(.5+.8*math.sin(clock*.8)), 0, 0))
    if index >= 5 and close(FACTORY):
        brush.add("furnace", at(FACTORY, 17.5, 0, 14.5), 1., (-.25, 0, 0))
    if index >= 8 and not stage(story, 8, 8) and close(JOINT) and not (index == 8 and story.step == 8):
        beam(brush, (JOINT[0]-20.5, FLOOR+5.5, JOINT[1]-3.5), 0.)
    if stage(story, 8, 8) and close(JOINT):
        beam(brush, (JOINT[0]-20.5, FLOOR+5.5, JOINT[1]-3.5), 7.5+7.5*math.sin(clock*.5))
    # Trains, lifts and cable car.
    own = story.train
    if scene != 2:
        a, c, _ = railway.pose(own["at"])
        if math.hypot(a-x, c-z) < 150:
            locomotive(brush, own["at"], stage(story, 2, 7), session.turned)
        if abs(own["speed"]) > .5:
            brush.loop("train", (a, y, c), .55, 90, .8+.35*min(1., abs(own["speed"])/17))
    if index > 6 or index == 6 and story.step > 8:
        s = freight(session, clock)
        a, c, _ = railway.pose(s)
        if math.hypot(a-x, c-z) < 150:
            locomotive(brush, s, True, clock*2.2 % 1., (10, 6, 10))
            brush.loop("train", (a, y, c), .6, 60)
    if stage(story, 6, 6) and close(JUNCTION, 130):
        elevator(brush, RIDES["tower"].place(session.cabins["tower"]))
    if stage(story, 6, 7) and close(JUNCTION, 170):
        cable(brush, session.cabins["cable"] if story.riding == "cable" or scene != 6 else .5+.3*math.sin(clock*.3))
    # Smoke of the works which run again.
    if session.scene is None:
        near = sorted((math.hypot(site[0]+a-x, site[1]+c-z), number) for number, (site, a, c, _, mission) in enumerate(CHIMNEYS)
                      if index > mission)
        for away, number in near[:2]:
            if away < 90:
                site, a, c, high, _ = CHIMNEYS[number]
                brush.draws.extend(session.stage.cloud(brush.ui, session.finale_meshes, f"chimney{number}", "smoke",
                                                       at(site, a+1, high, c+1), CLOTHING, brush.params, .6))
                brush.loop("steam", at(site, a+1, 2, c+1), .45, 50)
        if index > 5 and close(FACTORY, 45):
            brush.loop("conveyor", at(FACTORY, 0, 2, 0), .45, 55)
        elif index < 9 and story.step and close(SITES[index], 40):
            brush.loop("gears", at(SITES[index], 0, 2, 0), .32, 50)
    # The head of the titan, beyond the northern edge.
    if story.over:
        blink = 0. if clock % 9 < .25 else 1.
        brush.position, kept = (352., y, 40.), brush.position
        brush.add(f"titan head{round(4*blink)}", (352.5, GROUND-34+1.5*math.sin(clock*.5), 46.), 6.)
        brush.position = kept
        for number in range(5):
            angle = clock*.16+number*1.26
            brush.bird(at(HEART, 26*math.sin(angle), 15+number*2, 26*math.cos(angle)), angle/math.tau+.25, number)


def air(brush, session):
    """Dust of rust before the awakening."""
    if brush.position[1] > GROUND-4 and session.world.index < 4:
        brush.weather("dust", 40, .06, 3.)


def explorer(brush, place, points, t, pace=1.5, raised=0., variation=0):
    """A person on the way between points given to `place`."""
    spot, yaw, gait, step = walk([place(*point) for point in points], t, pace)
    brush.person(spot, gait, yaw, variation, raised=raised, step=step)


def closing(session, brush, index, t, puff):
    """Effects of a mission ending. `puff` adds a cloud of grains."""
    clock = brush.clock

    def here(x, y, z):
        return at(SITES[index], x, y, z)

    if index == 0:
        brush.add("door leaf", here(3.5, 4.2*ease((t-.8)/3), -10.5))
        puff("door", "dust", here(3.5, .2, -10), CLOTHING, .8*(1-ease((t-1)/2.4)))
        puff("sparks", "sparks", here(1, 4.4, -10), SEAM, ease((t-.8)/.3)*(1-ease((t-3.4)/.6)))
        explorer(brush, here, ((5, 0, -5), (3.5, 0, -8.4)), t, 1.1, wave(t-3.6))
    elif index == 1:
        for step in range(5):
            down = ease((t-1.5-step*.7)/1.4)
            brush.shapes(("bridge leaf",), lambda: (((0, 0, 1.), (3., .16, 1.9), FRAME), ((0, .1, 1.), (2.6, .08, 1.7), CLOTHING)),
                         here(-2.5-1.9*step, 1.2-1.1*down, 14.5), 1., -.25)
        puff("wheel", "splash", here(-6, .4, 11), FLUID, ease(t/1.))
        puff("saw", "sparks", here(10.5, 1.6, -4.5), SEAM, .7)
        explorer(brush, here, ((4, 0, 12), (0, 0, 13)), t, 1.1, wave(t-4.6))
    elif index == 2:
        s = railway.closest(STEAM[0]-6, STEAM[1]+20)+26*ease((t-1.5)/8)
        locomotive(brush, s, True, s/3.6 % 1.)
        a, c, yaw = railway.pose(s)
        stack = a+2.4*math.sin(yaw), FLOOR+4.2, c+2.4*math.cos(yaw)
        puff("stack", "smoke", stack, CLOTHING, 1., (3*math.sin(yaw), 0., 3*math.cos(yaw)))
        for side in (-1.5, 1.5):
            puff(f"valve{side}", "steam", (a+side*math.cos(yaw), FLOOR+.6, c-side*math.sin(yaw)), CLOTHING, 1-ease((t-6)/2))
        explorer(brush, here, ((-4, 0, 11), (1, 0, 13)), t, 1.3, wave(t-4))
    elif index == 3:
        for step, (a, c) in enumerate(((-15, -12), (-15, -2), (-13, 8), (14, 10), (-1, 4), (5, 4), (1, -13))):
            lit = ease((t-1.4-step*.55)/.4)
            if lit > .5:
                brush.add("goal", here(a+.5, 1.9, c+.5), .45)
                puff(f"lamp{step}", "motes", here(a+.5, 2, c+.5), SEAM, .5*lit)
        explorer(brush, here, ((4, 0, 0), (1, 0, -5)), t, 1.2, wave(t-5))
        for step, (a, c) in enumerate(((-12, -9), (-11, 0), (9, 12))):
            explorer(brush, here, ((a, 0, c), (a+3, 0, c+4)), t-3-step*.4, .8, wave(t-7), step % 3)
    elif index == 4:
        for step, (a, c) in enumerate(((-5, -4), (-5, 0), (-5, 4), (-1, -2), (-1, 3), (3, 0), (7, 0))):
            if t > 1.2+step*.35:
                brush.shapes(("lit lamp",), lambda: (((0, 0, 0), (.5, .5, .5), GREEN),), here(a+.5, 1.9, c+.5))
        puff("door", "dust", here(7.5, .2, -10.6), CLOTHING, ease((t-4.4)/.3)*(1-ease((t-7)/1.5)))
        explorer(brush, here, ((5, 0, -1.5), (6.4, 0, -7)), t-1, 1., wave(t-7))
    elif index == 5:
        for step in range(3):
            puff(f"press{step}", "steam", here(-6+step*6, 1., -16), CLOTHING, .5+.5*math.sin(t*3+step*2))
        puff("full", "sparks", here(12, 1.4, -15), SEAM, ease((t-4.6)/.3)*(1-ease((t-7)/1)))
        explorer(brush, here, ((8.6, 0, -9), (10.4, 0, -12.4)), t, 1., wave(t-5.4))
    elif index == 6:
        explorer(brush, here, ((12, 0, 2), (9, 0, 5)), t, 1., wave(t-5))
        s = railway.closest(*JUNCTION)-40+9*t
        locomotive(brush, s, True, s/3.6 % 1., (10, 8, 10))
        a, c, yaw = railway.pose(s)
        puff("stack", "smoke", (a+2.4*math.sin(yaw), FLOOR+4.2, c+2.4*math.cos(yaw)), CLOTHING, 1., (9*math.sin(yaw), 0., 9*math.cos(yaw)))
    elif index == 7:
        for step, side in enumerate((-1.3, 1.3)):
            go = max(0., t-5-step*.3)
            place = here(9+side+side*go*.5, 0, 1+go*.9)
            brow = .05*math.sin(max(0., min(1., (t-1.6-step*.2)/1.2))*math.pi)
            walking(brush, place, 0. if go else -.6*side, clock if go else None)
            brush.draws[-3]["turn"] = (brush.draws[-3]["turn"][0], brow, 0)
        explorer(brush, here, ((6, 0, 6), (8, 0, 4.4)), t, 1., wave(t-2.4))
    elif index == 8:
        beam(brush, (JOINT[0]-20.5, FLOOR+5.5, JOINT[1]-3.5), 15*ease((t-.8)/2.4)*(1-ease((t-9)/2)))
        shown = ease((t-4.2)/2)
        if shown > .02:
            titan(brush, here(2.5, 13.5+.3*math.sin(clock), 16.5), STAND, None, 1., .34*shown, clock*.02)
            puff("vision", "motes", here(2.5, 10, 16.5), VEIN, shown)
        puff("jaw", "dust", here(-20, 3, -3), CLOTHING, 1-ease((t-2)/2))
        explorer(brush, here, ((8, 0, 1), (7, 0, 3)), t, .8, wave(t-7)*.8)


def camera(session, eye):
    """Keep the camera above the ground."""
    x, y, z = eye
    if y < GROUND-4 or y > 300:
        return eye
    floor = max(session.campaign.floor(math.floor(x)+a, math.floor(z)+b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    return x, max(y, floor+2.2), z


def play(ui, session, index, t):
    """Draw one frame of a mission ending. Return its length."""
    position = session.position
    try:
        return finale(ui, session, t) if index == 9 else ending(ui, session, index, t)
    finally:
        session.position = position


def ending(ui, session, index, t):
    text, site, shots = CLOSINGS[index]
    shots = [(end, [at(site, *eye) for eye in eyes], [at(site, *focus) for focus in focuses], angle)
             for end, eyes, focuses, angle in shots]
    last = length = shots[-1][0]
    flag = session.flags.cells(session).get(index)
    if flag:
        length = last+SALUTE
        shots.append(salute(session.campaign.solid, flag, length))
    eye, focus, angle = film(shots, t)
    session.climate = .04+.08*(index+ease((t-1.5)/6))
    session.campaign.climate = session.climate
    session.position = list(focus)
    # The lamps of the town light up at dusk.
    params = session.light(focus, round(7*ease(t/2.5)) if index == 3 and t < last else None)
    brush = session.brush(ui, params, focus)
    draws = session.landscape(ui, focus, params, brush, 3.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    closing(session, brush, index, t, puff)
    if flag and t > last:
        x, y, z = flag
        place, yaw, gait, step = walk(((x-2.5, y, z+2.5), (x-.7, y, z+1.4)), t-last, 1.6)
        brush.person(place, gait, yaw, raised=wave(t-last-1.5), step=step)
        puff("flag", "motes", (x+.5, y+3.5, z+.5), SEAM, 1-ease((t-last-2)/1.5))
    draws.extend(session.flags.draws(ui, session, focus))
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, angle)
    caption(ui, text)
    return length


def finale(ui, session, t):
    """The heart beats, the works start together, the land stands up and walks away."""
    story, clock = session.world, ui.time()
    outside = 28 <= t < 63
    session.climate = .80+.16*ease((t-12)/16)+.03*ease((t-46)/3)
    session.campaign.climate = session.climate
    if t < 12:
        angle = .9+t*.1
        far = 15-t*.45
        eye = below(.5+far*math.sin(angle), 3.+.25*t, 1.5+far*math.cos(angle))
        focus, fov = offset(CORE, (0, -2.5+1.6*ease(t/9), 0)), 62
    elif t < 28:
        eye, focus, fov = film([(end-12, eyes, focuses, 62) for end, eyes, focuses in FLIGHT], t-12)
    elif t < 48:
        # The camera leaves the back, then goes round the titan while it stands up.
        share = ease((t-28)/9)
        turn = 2.5+.045*(t-28)
        far, high = 24+58*share, 11+2*share-14*ease((t-36)/11)
        eye = offset(OUTSIDE, (far*math.sin(turn), high, far*math.cos(turn)))
        focus, fov = offset(OUTSIDE, (0, -1-9*share, -4*share)), 58
    elif t < 54:
        eye = offset(OUTSIDE, (14-.7*(t-48), -7+.4*(t-48), -80+.8*(t-48)))
        focus, fov = offset(OUTSIDE, (0, -1, -46)), 52
    elif t < 63:
        share = (t-54)/9
        eye = offset(OUTSIDE, (-84-18*share, -20+8*share, -52+14*share))
        focus, fov = offset(OUTSIDE, (4, -12, -6)), 58
    else:
        share = ease((t-63)/6)
        eye = below(6.5-2.5*share, 3.4-.6*share, 16.5)
        focus, fov = below(.4, 2.6+.4*share, 8), 64
    session.position = list(focus)
    params = session.light(focus)
    brush = session.brush(ui, params, focus)
    draws = [] if outside else session.landscape(ui, focus, params, brush, 8.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    if t < 12:
        force = beat(clock)
        puff("heart", "motes", CORE, VEIN, ease(t/3))
        puff("beat", "sparks", CORE, SEAM, force*ease((t-2)/2))
        for step in range(4):
            angle = math.tau*(step+.5)/4
            puff(f"piston{step}", "steam", below(17.5*math.sin(angle), 3.2, 17.5*math.cos(angle)), CLOTHING, ease((t-3-step*.5)/1))
        explorer(brush, below, ((4, 0, -4), (1.4, 0, -5.6)), t, 1., wave(t-7)*.8)
    elif t < 28:
        for number, (site, a, c, high, _) in enumerate(CHIMNEYS):
            if math.hypot(site[0]-focus[0], site[1]-focus[2]) < 90:
                puff(f"chimney{number}", "smoke", at(site, a+1, high, c+1), CLOTHING)
        for number in range(5):
            angle = clock*.3+number*1.3
            brush.bird(offset(focus, (18*math.sin(angle), 14+number*2, 18*math.cos(angle))), angle/math.tau+.25, number)
    elif outside:
        risen = ease((t-31)/13)
        height = CROUCH+(STAND-CROUCH)*risen
        pace = None if t < 53 else (t-53)*.13
        base = offset(OUTSIDE, (0, height-STAND, 0))
        titan(brush, base, height, pace, ease((t-49)/2.4), cascades=ease((t-33)/3)*(1-.6*ease((t-50)/8)))
        feet = OUTSIDE[1]-STAND-8.6
        for number, (a, c) in enumerate(((-21, -20), (21, -20), (-21, 20), (21, 20))):
            for side in (-3., 3.):
                puff(f"foot{number}{side}", "blast", (OUTSIDE[0]+a+side, feet, OUTSIDE[2]+c), CLOTHING, 1-.5*ease((t-46)/4))
        if t > 54:                               # two others, far away
            for number, (a, c, scale) in enumerate(((95, -40, .5), (120, 38, .42))):
                titan(brush, offset(OUTSIDE, (a, -20-number*3, c)), STAND, pace+number*.3, 1., scale, .04*number)
    else:
        explorer(brush, below, ((3.2, 0, 7.5), (.6, 0, 10.6)), t-63, 1.4, wave(t-67)*.7)
        puff("heart", "motes", CORE, VEIN)
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, fov)
    caption(ui, next(text for end, text in CAPTIONS if t < end or end == FINALE))
    return FINALE
