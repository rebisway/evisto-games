"""Living scenery, closing scenes and finale of the third campaign."""

import math

from .finale import ease, mix, offset
from .orma_scenes import caption
from .realms import (AIR, BED, EARTH, ESSENCE, FIRE, GATE, HEARTH, LAND, LIFE, LIGHT, METAL, PEDESTALS, SHADOW,
                     SITES, TIME, UNITY, VOLCANO, WATER)
from .staging import film, salute, walk, wave
from .building import FLOOR
from .voxels import BRONZE, CLOTHING, DARK, FLUID, GROUND, HULL, TRUNK

FINALE = 55.
WHITE = ESSENCE+9
# Closing scene of each mission: caption, site and shots, as (end, eyes, focuses, angle) from that site.
CLOSINGS = (
    ("The stones remember how to stand together", EARTH, (
        (4., ((-4, 2.4, 22), (-2.6, 2., 20.5)), ((0, 2, 6), (0, 4, 6)), 58),
        (9.5, ((-15, 3.4, 22), (-10, 2.6, 21)), ((0, 5.4, 6), (0, 6.4, 6)), 60))),
    ("The river finds its bed again", WATER, (
        (4., ((-3, 3.4, -4), (-5, 2.4, -5.5)), ((-12, .6, -12), (-13, .6, -12)), 58),
        (9.5, ((-26, 11, -25), (-6, 7, -27)), ((-13, 0, -10), (-12, 0, -9)), 60))),
    ("The mountain goes to sleep", FIRE, (
        (4., ((7, 2.8, 13), (5.6, 2.4, 10)), ((0, 8, -30), (0, 12, -34)), 62),
        (9.5, ((-24, 21, 0), (-13, 29, -10)), ((0, 22, -40), (0, 23, -42)), 60))),
    ("The wind has found its road", AIR, (
        (4., ((9, 3.4, 0), (11.5, 2.6, -3)), ((17, 7.4, -12), (17, 7.6, -12)), 62),
        (9.5, ((-26, 16, 20), (-8, 24, 26)), ((8, 16, -12), (12, 22, -8)), 62))),
    ("One ray holds every colour", LIGHT, (
        (4., ((-7, 4.4, -1), (-5.6, 3.6, -2.6)), ((0, 2.8, -12), (0, 2.4, -10.5)), 60),
        (9.5, ((25, 10, 9), (12, 7, 11)), ((0, 3, -13), (2, 5, -13)), 60))),
    ("The dusk keeps watch", SHADOW, (
        (4., ((6.1, 2.5, 6.6), (5., 2.2, 5.4)), ((0, 1.2, 0), (0, 1.2, 0)), 58),
        (9.5, ((-13, 8, 15), (9, 6, 15)), ((0, 1, 0), (0, 1, 0)), 58))),
    ("The guardian stands up", METAL, (
        (4.5, ((-6, 1.6, 23), (-8.5, 1.5, 22.5)), ((-12, 2.4, 16), (-12, 3.2, 16)), 58),
        (9.5, ((-1, 5, 28), (-15, 3.6, 28)), ((-10, 2.4, 16), (-11, 2.8, 16)), 60))),
    ("Every seed was only waiting", LIFE, (
        (4., ((10, 2.6, 13), (9, 2.3, 12)), ((2.5, 2, 10.5), (2.5, 3.6, 10.5)), 60),
        (9.5, ((-11, 9, 26), (0, 7, 27)), ((2, 4, 8), (2, 5, 8)), 60))),
    ("A whole day in one breath", TIME, (
        (4., ((-1.4, 4.4, -4), (-.8, 3.2, -7)), ((.5, 6.5, -20), (.5, 6.5, -20)), 62),
        (9.5, ((-19, 11, 7), (15, 9, 5)), ((0, 6, -18), (0, 6, -18)), 60))),
)
SALUTE = 4.
# Realms which the wave crosses in the finale.
VIEWS = (0, 2, 4, 6, 7)
FINALE_CAPTIONS = (
    (12, "Nine essences, one Heart"), (25, "Realm after realm, the colours return"),
    (42, "A tree older than the world"), (FINALE, "What was divided is one again"),
)
MILL = (17.5, 7.4, -11.4)       # middle of the wheel, from the realm of air


def at(site, x, y, z):
    return site[0]+x, FLOOR+y, site[1]+z


def past(story, mission, step=0):
    """Whether an objective is complete."""
    return story.index > mission or story.index == mission and story.step > step


def curtain(brush, place, size, material, turn=0.):
    """Sheet of light in a gate."""
    brush.shapes(("curtain", size, material), lambda: (((0, 0, 0), (*size, .06), material),), place, 1., turn)


def deer(brush, place, yaw, pace):
    """An animal, whose legs move with `pace`, the time since its first step, or stay still with None."""
    pose = 0 if pace is None else 1+int(pace*6) % 4
    brush.add(f"deer{pose}", place, 1., (yaw/math.tau, 0, 0))


def roam(brush, site, center, radius, index, clock):
    """An animal which walks around, and stops from time to time."""
    phase = clock*.09+index*1.7
    whole, share = divmod(phase, 1.)
    turn = whole*1.9+min(1., share/.7)*1.9
    a, c = center[0]+radius*math.sin(turn), center[1]+radius*math.cos(turn)
    deer(brush, at(site, a, 0, c), turn+math.pi/2, clock if share < .7 else None)


def extras(brush, session):
    """Moving parts which show the progress of each realm."""
    story, clock = session.world, brush.clock
    x, _, z = brush.position

    def close(site, reach=85):
        return math.hypot(x-site[0], z-site[1]) < reach

    for index, site in enumerate(SITES[:min(story.index, 9)+1]):
        if close(site, 70):
            curtain(brush, at(site, GATE[0]+.5, 2, GATE[1]+.5), (3., 4.), ESSENCE+index)
        if story.index > index and index < 9 and close(site, 60) and session.scene is None:
            # Pilgrims come back to the restored realms.
            homes = [(site[0]+a, FLOOR, site[1]+c) for a, c in ((-14, 19), (8, 22), (-3, 20))]
            for person in session.motion.crowd(brush.ui, f"realm {index}", session, homes, 7.).near(brush.position, 60):
                brush.person(person.at, person.gait, person.yaw, (person.index+index) % 3, step=person.step)
    if close(EARTH) and story.index > 0 and session.scene is None:
        arch(brush, clock, 99.)
    if close(WATER) and story.index > 1 and session.scene is None:
        river(brush, 1.)
    if close(FIRE):
        if past(story, 2, 3):
            for a, c in HEARTH:
                brush.add("brazier", at(FIRE, a+.5, -.3, c+.5), 1.)
        if past(story, 2, 6):
            for a, c in ((-14, 1), (-17, 5), (-21, 9), (-13, 11)):
                brush.add("brazier", at(FIRE, a+.5, 1., c+.5), .8)
    if close(AIR, 120):
        blades = 4 if past(story, 3, 2) else sum(story.task(3, 2).hits) if story.index == 3 and story.step == 2 else 0
        spin = clock*.09 if past(story, 3, 4) else clock*.02 if blades == 4 else 0.
        brush.add(f"mill{blades}", at(AIR, *MILL), 1., (0, 0, spin % 1.))
        if story.index > 3:
            for index in range(4):
                brush.bird(at(AIR, 14*math.sin(clock*.2+index), 13+index*2, 14*math.cos(clock*.2+index)),
                           (clock*.2+index)/math.tau+.25, index)
    if close(LIGHT, 120) and past(story, 4, 5):
        tower = story.task(4, 5).center()
        high = max((cell[1] for _, cells in story.task(4, 5).pieces for cell in cells), default=FLOOR)
        brush.add("orb4", (tower[0]+.5, high+1.8, tower[2]+.5), .8)
        if past(story, 4, 6):
            brush.shapes(("sweep",), lambda: (((0, 0, 11), (.12, .12, 22), WHITE),),
                         (tower[0]+.5, high+1.8, tower[2]+.5), 1., (clock*.05) % 1.)
    if close(METAL):
        joints = story.task(6, 7).hits if story.index >= 6 else ()
        count = 3 if past(story, 6, 7) else sum(joints)
        if session.scene is None or session.scene[0] != 6:
            brush.add(f"golem{count}", at(METAL, -11.5, 0, 16.5), 1.25)
    if close(LIFE):
        healed = past(story, 7, 2)
        for index, (a, c) in enumerate(((18, 7), (17, -9), (-18, -17))):
            if healed:
                roam(brush, LIFE, (a, c) if story.index == 7 else ((-7.5, -8), (0, -9), (8, -9))[index], 3., index, clock)
            else:
                deer(brush, at(LIFE, a+.8, 0, c+.5), index*2., None)
        for index, a in enumerate((2, 7, 12)):
            brush.add(("flower", "sprout", "bulb")[index], at(LIFE, a+.5, 0, 2.6), 1.2 if past(story, 7, 3) else .5)
        if story.index > 7 and session.scene is None:
            brush.add("oak", at(LIFE, 2.5, 0, 10.5), 2.6)
    if close(TIME, 110):
        speed = .03 if past(story, 8, 8) else 0.
        hands(brush, clock*speed)
    if close(UNITY):
        if past(story, 9, 2) and not story.over:
            brush.add("crucible", at(UNITY, .5, 0, 1.5))
        if story.index == 9 and session.scene is None:
            if story.step == 3:
                for index, (a, c) in enumerate(((-4, 5), (5, 3), (4, -4))):
                    brush.add(f"orb{(1, 4, 5)[index]}", at(UNITY, a+.5, 1.5, c+.5), .3)
            if story.step > 7:
                brush.add("orb9", at(UNITY, .5, 2.1+.15*math.sin(clock*1.6), 1.5), .45)
        if story.over and session.scene is None:
            door(brush, 1.)


def door(brush, grown):
    """Passage between the roots of the world tree."""
    for side in (-1.7, 1.7):
        brush.shapes(("door post",), lambda: (((0, 2., 0), (.6, 4., .7), TRUNK), ((0, 2.6, .37), (.3, .3, .05), WHITE)),
                     at(UNITY, .5+side, -4*(1-grown), 6.5))
    brush.shapes(("door top",), lambda: (((0, 0, 0), (4.6, .7, .8), TRUNK), ((0, 0, .42), (1.6, .3, .05), WHITE)),
                 at(UNITY, .5, 4.2-4.6*(1-grown), 6.5))
    if grown > .8:
        curtain(brush, at(UNITY, .5, 1.95, 6.5), (2.8, 3.9), WHITE)


def arch(brush, clock, t):
    """Stones which float side by side as a bridge."""
    for step in range(11):
        risen = ease((t-1.-step*.35)/1.8)
        share = step/10
        height = (3.2+4.4*math.sin(math.pi*share)+.12*math.sin(clock*1.1+step))*risen-.6*(1-risen)
        brush.shapes(("bridge stone", step % 3), lambda: (((0, 0, 0), (2., .8+.2*(step % 3), 2.3), HULL),
                                                         ((0, .5+.1*(step % 3), 0), (1.7, .08, 2.), LAND)),
                     at(EARTH, -11+share*23, height, 6.5), 1., .02*math.sin(step*2.3))


def river(brush, share):
    x0, x1, z0, z1 = BED
    long, wide = x1-x0+1, z1-z0+1
    brush.shapes(("river",), lambda: (((0, 0, 0), (long, .1, wide), FLUID),),
                 at(WATER, (x0+x1+1)/2, -.05+.75*share, (z0+z1+1)/2))


def hands(brush, turns):
    """Hands of the great clock, on its northern wall."""
    for long, speed in ((3.8, 12.), (2.4, 1.)):
        brush.shapes(("hand", long), lambda: (((0, long/2, 0), (.34, long, .14), BRONZE),),
                     at(TIME, .5, 6.5, -18.8+.2*(speed > 1)), 1.)
        brush.draws[-1]["turn"] = (0, 0, -turns*speed % 1.)


def air(brush, session):
    """What floats around the player in some realms."""
    x, _, z = brush.position
    if math.hypot(x-WATER[0], z-WATER[1]) < 55 and session.world.index > 1 and (brush.clock/80) % 1. < .3:
        brush.weather("drop", 120, 2.)
    elif min(math.hypot(x-a, z-b) for a, b in (FIRE, AIR)) < 55:
        brush.weather("dust", 70, .06, 5.)


def explorer(brush, site, points, t, pace=1.5, raised=0., variation=0):
    """The player, on the way between places of a site."""
    place, yaw, gait, step = walk([at(site, *point) for point in points], t, pace)
    brush.person(place, gait, yaw, variation, raised=raised, step=step)


def closing(session, brush, index, t, puff):
    """Effects of a mission ending. `puff` adds a cloud of grains."""
    story, clock = session.world, brush.clock
    if index == 0:
        explorer(brush, EARTH, ((-3, 0, 16), (1.5, 0, 14.)), t, 1.3, wave(t-4.4))
        arch(brush, clock, t)
        for step in range(0, 11, 3):
            puff(f"stone{step}", "dust", at(EARTH, -11+step*2.3, .1, 6.5), LAND, 1-ease((t-1.-step*.35)/2))
    elif index == 1:
        explorer(brush, WATER, ((-11, 0, -6.6), (-15, 0, -6.8)), t, 1.3, wave(t-4.4))
        river(brush, ease((t-1)/5))
        brush.weather("drop", 200, 2.1)
        for step in range(3):
            puff(f"rapids{step}", "splash", at(WATER, -19+step*4.5, .4, -11.5), FLUID, ease((t-1.2-step*.8)/1))
    elif index == 2:
        explorer(brush, FIRE, ((5, 0, 7), (2.6, 0, 2.6)), t, 1.1, wave(t-4.8))
        crater = (VOLCANO[0]+.5, GROUND+29., VOLCANO[1]+.5)     # just above the rim
        puff("crater", "blast", crater, CLOTHING, .8*(1-ease((t-6)/3)))
        puff("sparks", "sparks", crater, ESSENCE+2, 1-ease((t-4.5)/2))
        puff("forge", "sparks", at(FIRE, 17, .8, 10.5), ESSENCE+2)
    elif index == 3:
        explorer(brush, AIR, ((12, 0, -4), (14, 0, -6)), t, .9, wave(t-2.4))
        for step in range(3):
            angle = t*.42+step*2.1
            place = at(AIR, 8+19*math.sin(angle), 15+step*3+math.sin(t+step), -8+19*math.cos(angle))
            brush.add("glider", place, 1.2, (angle/math.tau+.25, 0, .05))
        for step in range(14):
            angle = t*.9+step*.45
            brush.shapes(("stream",), lambda: (((0, 0, 0), (.16, .16, .5), WHITE),),
                         at(AIR, 17.5+(2+step*.35)*math.sin(angle), 1+step*1.6, -11.4+(2+step*.35)*math.cos(angle)), 1.5,
                         angle/math.tau+.25)
    elif index == 4:
        explorer(brush, LIGHT, ((0, 0, -20), (0, 0, -9.5)), t, 1.5, wave(t-7.6))
        for color, turn in ((2, -.5), (7, 0.), (8, .5)):
            long = 26*ease((t-1.5)/3)
            if long > 1:
                sn, cs = math.sin(turn), math.cos(turn)
                for step in range(round(long)):
                    brush.shapes(("ray of", color), lambda: (((0, 0, .5), (.16, .16, 1.), ESSENCE+color),),
                                 at(LIGHT, .5+sn*step, 2.4, -20+cs*step), 1., turn/math.tau)
        puff("hall", "motes", at(LIGHT, 0, 1, -17), WHITE, ease((t-1)/1))
        puff("hall", "sparks", at(LIGHT, 0, 6.8, -18), WHITE, ease((t-4)/1)*(1-ease((t-8)/1)))
    elif index == 5:
        explorer(brush, SHADOW, ((3, 0, 4), (.5, 0, 1.8)), t, 1., wave(t-6)*.7)
        first = len(brush.draws)
        for step in range(7):
            angle = math.tau*step/7+.3
            far, close = 13.+step % 3, 5.4
            explorer(brush, SHADOW, [(math.sin(angle)*away, 0, math.cos(angle)*away) for away in (far, close)], t-.2*step, 1.6,
                     wave(t-7.2-step*.12))
        for draw in brush.draws[first:]:
            draw["color"] = "#5a4a9c"
        for step in range(9):
            angle = math.tau*step/9
            if t > 1.5+step*.3:
                brush.add("night flower", at(SHADOW, 3.4*math.sin(angle), 0, 3.4*math.cos(angle)), 1.2)
        puff("dusk", "motes", at(SHADOW, 0, .4, 0), ESSENCE+5)
    elif index == 6:
        brush.add("golem2" if t < 1.8 else "golem3", at(METAL, -11.5, 0, 16.5), 1.25)
        for step, (a, c) in enumerate(((-13, 17), (-10, 17), (-11.5, 17.4))):
            puff(f"joint{step}", "sparks", at(METAL, a, 1.7, c), ESSENCE+6, ease((t-.6-step*.3)/.3)*(1-ease((t-2.6)/.8)))
        puff("feet", "dust", at(METAL, -11.5, .1, 17), DARK, ease((t-1.7)/.2)*(1-ease((t-3)/1)))
        explorer(brush, METAL, ((-6, 0, 14), (-8.5, 0, 14.8)), t, 1.1, wave(t-3.6))
    elif index == 7:
        grown = ease((t-1)/6)
        brush.add("oak", at(LIFE, 2.5, 0, 10.5), .7+1.9*grown)
        puff("leaves", "motes", at(LIFE, 2.5, 1.+4*grown, 10.5), ESSENCE+7)
        explorer(brush, LIFE, ((7, 0, 14.5), (5.6, 0, 13)), t, .9, wave(t-2.6))
        for step in range(3):
            points = [at(LIFE, a+step*1.6, 0, c-step*1.2) for a, c in ((-14, 4), (-3, 7), (-1, 8))]
            place, yaw, _, moving = walk(points, t-.5*step, 1.5)
            deer(brush, place, yaw+math.pi, t+step*.2 if moving else None)
        for step in range(5):
            angle = clock*.5+step*1.2
            brush.bird(at(LIFE, 2+8*math.sin(angle), 8+step*.8, 9+8*math.cos(angle)), angle/math.tau+.25, step)
    elif index == 8:
        hands(brush, t*.22)
        explorer(brush, TIME, ((-5, 0, -9), (-2, 0, -14)), t, 1.1, wave(t-5))
        angle = math.tau*(t/4.75)
        for body, turn in (("orb4", angle), ("orb8", angle+math.pi)):
            place = at(TIME, 17*math.sin(turn), 7+13*math.cos(turn), -27)
            if place[1] > FLOOR+1:
                brush.add(body, place, 1.5)
        puff("clock", "motes", at(TIME, 0, 5, -18), ESSENCE+4)


def camera(session, eye):
    """Keep the camera above the ground."""
    x, y, z = eye
    floor = max(session.campaign.floor(math.floor(x)+a, math.floor(z)+b) for a in (-1, 0, 1) for b in (-1, 0, 1))
    return x, max(y, floor+2.2), z


def play(ui, session, index, t):
    """Draw one frame of a mission ending. Return its length."""
    position = session.position
    if index == 9 and math.hypot(position[0]-UNITY[0], position[2]-UNITY[1]) < 10:
        # The world tree grows where the player stood: the game resumes in front of its door.
        position, session.yaw = [UNITY[0]+.5, GROUND+1., UNITY[1]+13.5], math.pi
    try:
        return finale(ui, session, t) if index == 9 else ending(ui, session, index, t)
    finally:
        session.position = position
        session.campaign.tree = None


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
    session.climate = .05+.09*(index+ease((t-1.5)/6))
    session.campaign.climate = session.climate
    session.position = list(focus)
    # Days and nights follow each other around the great clock.
    params = session.light(focus, round(4.5-4.5*math.cos(math.tau*t/4.75)) if index == 8 and t < last else None)
    brush = session.brush(ui, params, focus)
    draws = session.landscape(ui, focus, params, brush, 3.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    closing(session, brush, index, t, puff)
    if flag and t > last:
        x, y, z = flag
        place, yaw, gait, step = walk(((x-2.5, y, z+2.5), (x-.7, y, z+1.4)), t-last, 1.6)
        brush.person(place, gait, yaw, raised=wave(t-last-1.5), step=step)
        puff("flag", "motes", (x+.5, y+3.5, z+.5), ESSENCE+index, 1-ease((t-last-2)/1.5))
    draws.extend(session.flags.draws(ui, session, focus))
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, angle)
    caption(ui, text)
    return length


def wavefront(brush, site, radius, material):
    """Ring of light which runs over a realm."""
    count = 40
    for index in range(count):
        angle = math.tau*index/count
        x, z = site[0]+radius*math.sin(angle), site[1]+radius*math.cos(angle)
        height = brush.campaign.floor(math.floor(x), math.floor(z))+1.2
        brush.shapes(("wave", material), lambda: (((0, .5, 0), (1.2, 2.4, .3), material),), (x, height, z), 1., angle/math.tau)


def finale(ui, session, t):
    """The birth of the world: the essences merge, a wave crosses the realms, the tree grows, a door opens."""
    story, clock = session.world, ui.time()
    heart = at(UNITY, .5, 5.2, 1.5)
    view = None
    if t < 12:
        angle = .5+t*.09
        eye = offset(heart, (math.sin(angle)*(14-t*.35), 2.6+.2*t, math.cos(angle)*(14-t*.35)))
        focus = offset(heart, (0, -1.6+1.4*ease(t/10), 0))
    elif t < 25:
        view = min(len(VIEWS)-1, int((t-12)/2.6))
        site, share = SITES[VIEWS[view]], (t-12-2.6*view)/2.6
        away = math.atan2(site[0]-UNITY[0], site[1]-UNITY[1])+.6-.35*share
        eye = at(site, 44*math.sin(away), 25-3*share, 44*math.cos(away))
        focus = at(site, 0, 3, 0)
    elif t < 42:
        share = ease((t-25)/15)
        angle = 1.1+.75*share
        eye = at(UNITY, math.sin(angle)*(19+47*share), 3+23*share, math.cos(angle)*(19+47*share))
        focus = at(UNITY, .5, 2+22*share, .5)
    elif t < 50:
        share = ease((t-42)/8)
        eye, focus = at(UNITY, *mix((10, 3.4, 22), (5.5, 2.1, 17), share)), at(UNITY, .5, 2.3, 7)
    else:
        share = ease((t-50)/5)
        eye, focus = at(UNITY, *mix((9, 4, 23), (26, 17, 62), share)), at(UNITY, .5, 3+17*share, 4)
    session.climate = .86+.13*ease((t-11)/14)
    session.campaign.climate = session.climate
    session.campaign.tree = ease((t-26)/13)
    params = session.light(focus)
    brush = session.brush(ui, params, focus)
    brush.campaign = session.campaign
    state, story.index, story.step = (story.index, story.step), 9, 3      # the essences are drawn by the scene itself
    session.position = list(focus)
    draws = session.landscape(ui, focus, params, brush, 8.)
    story.index, story.step = state

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    if t < 12:
        merged = ease((t-8.5)/2.5)
        for index, (x, z) in enumerate(PEDESTALS):
            start = at(UNITY, x+.5, 1.4, z+.5)
            left = ease((t-.5-index*.25)/2.5)
            angle = math.atan2(x, z)+max(0., t-.5)*(.5+.05*t)
            reach = 6.5*(1-merged)
            orbit = offset(heart, (reach*math.sin(angle), .9*math.sin(angle*2+index)*(1-merged), reach*math.cos(angle)))
            if merged < .98:
                brush.add(f"orb{index}", mix(start, orbit, left), .34+.12*left)
        brush.add("orb9", heart, .45+1.1*merged)
        puff("heart", "motes", heart, WHITE, ease(t/3))
        puff("burst", "blast", heart, WHITE, ease((t-10.6)/.4))
        explorer(brush, UNITY, ((4, 0, 14), (1.5, 0, 12)), t, .9, wave(t-6)*.6)
    elif view is not None:
        radius = 4+34*((t-12-2.6*view)/2.6)
        wavefront(brush, SITES[VIEWS[view]], radius, ESSENCE+VIEWS[view])
        puff("realm", "motes", at(SITES[VIEWS[view]], 0, 2, 0), ESSENCE+VIEWS[view])
    else:
        grown = session.campaign.tree
        if t < 42:
            for step in range(5):
                angle = math.tau*step/5
                puff(f"soil{step}", "blast", at(UNITY, 5*math.sin(angle), .2, 5*math.cos(angle)), TRUNK, .8*(1-ease((t-31)/6)))
            puff("sap", "motes", at(UNITY, .5, 4+30*grown, .5), WHITE)
            explorer(brush, UNITY, ((8, 0, 13), (12, 0, 16)), t-25.5, 1.4, variation=0)
        if t > 40:
            door(brush, ease((t-41)/4))
            puff("door", "motes", at(UNITY, .5, 2, 8), WHITE, ease((t-44)/1))
            explorer(brush, UNITY, ((4.5, 0, 14.5), (1.6, 0, 9.4)), t-42.5, 1.3, wave(t-48))
            # Pilgrims of the nine realms arrive.
            for index in range(9):
                angle = -.9+index*.23
                far = 21+index % 3*2
                explorer(brush, UNITY, [(math.sin(angle)*away, 0, math.cos(angle)*away) for away in (far, 11.5+index % 3)],
                         t-43-index*.3, 1.5, wave(t-50-index*.1) if index % 2 else 0., index % 3)
        for index in range(5):
            angle = clock*.22+index*1.3
            brush.bird(at(UNITY, 15*math.sin(angle), 14+index*2.4, 15*math.cos(angle)), angle/math.tau+.25, index)
    draws.extend(session.flags.draws(ui, session, focus))
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, 58)
    caption(ui, next(text for end, text in FINALE_CAPTIONS if t < end or end == FINALE))
    return FINALE
