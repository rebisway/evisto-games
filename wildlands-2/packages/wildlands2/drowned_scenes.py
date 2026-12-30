"""Living scenery, closing scenes and finale of the fourth campaign."""

import math

from .drowned import (BIG_LIGHT, BREACHES, BUBBLE, CAMP, CANVAS, CITY, COLONY, DEPTH, GLOW, ISLE, LAMP, LANDING, LIGHT, PORT, QUAYS,
                      REGULATORS, RIFT, RIFT_BED, RIVERBED, SHALLOWS, SPRINGS, VENTS, YARD, elevation)
from .drowned_puzzles import bubbles, ripple
from .finale import ease, mix, offset
from .orma_scenes import caption
from .staging import film, salute, walk, wave
from .voxels import BRONZE, DARK, GROUND, HULL, RED, SAND

FINALE = 70.
DRY = GROUND+1               # level of the floor of the islands and of the decks
WET = DRY-.45                # surface of the sea before the finale
# Closing scene of each mission: caption, site, level of its floor, and shots as (end, eyes, focuses, angle) from there.
CLOSINGS = (
    ("One fire, and a harbour on the horizon", CAMP, DRY, (
        (4., ((-2.6, 2.4, 6.8), (-1.8, 2., 5.8)), ((4, 1., 3.4), (3.2, 1., 3)), 56),
        (9.5, ((-6, 3.4, -9), (-9, 6., -12)), ((3, 1.2, 3), (20, 2, 14)), 60))),
    ("The light burns, the boat is ready", PORT, DRY, (
        (4., ((14, 3., 26), (10, 2.4, 26)), ((4, 4.6, 20), (4, 5.6, 20)), 58),
        (9.5, ((14, 6.4, -14), (18, 4.6, -10)), ((31, 1, -5), (40, 1, -4)), 60))),
    ("Behind the lock, the shape of a city", CITY, RIVERBED+1, (
        (4.5, ((-2, 1.8, 30), (-1, 2.2, 22)), ((0, 5, 0), (0, 7, -8)), 62),
        (9.5, ((-2, 8, 52), (-2, 14, 60)), ((0, 9, 0), (0, 12, -10)), 62))),
    ("One lamp after the other, the street wakes up", CITY, RIVERBED+1, (
        (4., ((-16, 2., 3), (-19, 2.2, 1)), ((-28, 2.4, -3), (-28, 2.4, -3)), 62),
        (9.5, ((9, 5, 22), (8, 9, 29)), ((-2, 5, -8), (-2, 8, -12)), 62))),
    ("The light crosses the sea again", LIGHT, DRY, (
        (4., ((10, 5, 8), (13, 9, 9)), ((-1, 16, -13), (-1, 23, -13)), 62),
        (9.5, ((26, 21, -32), (31, 28, -24)), ((-4, 18, 10), (-4, 14, 30)), 62))),
    ("Down there, something answers", YARD, DRY, (
        (4., ((29, 3., 17), (31, 2.2, 15)), ((16, 0, 7), (20, -.5, 7)), 58),
        (9.5, ((58, -1.5, 25), (64, -4.5, 27)), ((55, -5, 8), (68, -9.5, 8)), 60))),
    ("The land is still there, under the sea", RIFT, RIFT_BED+1, (
        (4., ((4.8, 2.6, -8.6), (4., 2.4, -9.2)), ((-.4, 1.8, -12.6), (0, 2., -12.6)), 62),
        (9.5, ((5, 3.6, -8.4), (-4.6, 3.8, -8.4)), ((0, 2.2, -13), (0, 2.2, -13)), 62))),
    ("Every quay hoists its flag", COLONY, DRY, (
        (4., ((16, 5, 19), (13, 4, 17)), ((-2, 1, 4), (-2, 1.4, 2)), 60),
        (9.5, ((-42, 15, 34), (-30, 19, 42)), ((0, 0, 4), (0, 0, 4)), 60))),
    ("The three wheels turn. The sea is listening", REGULATORS[2], DEPTH+1, (
        (4.5, ((9, 3.4, 15), (6, 3.6, 13)), ((0, 5, 2), (0, 5, 2)), 62),
        (9.5, ((-4, 3.8, -8.8), (-2.8, 3.4, -9.2)), ((.6, 1.5, -11.8), (.6, 1.7, -11.6)), 62))),
)
SALUTE = 4.
FINALE_CAPTIONS = (
    (12, "One sign changes, and the wheels turn back"), (25, "The roofs first"), (38, "Then the avenues, one after the other"),
    (52, "The boats touch land"), (FINALE, "After three hundred years, we can at last walk towards the horizon"),
)
# Where people live at each stage of the story.
HOMES = ((-4, 6), (6, 2), (-26, -1), (24, -1), (1, 24))
STREETS = ((0, 10), (-14, 2), (13, -2), (3, -12), (-20, 9), (20, 10))


def past(story, mission, step=0):
    """Whether an objective is complete."""
    return story.index > mission or story.index == mission and story.step > step


def at(site, level, x, y, z):
    return site[0]+x, level+y, site[1]+z


def smoke(brush, place, height, count, material, spread=.6):
    """Column which rises and swells."""
    x, y, z = place
    for index in range(count):
        share = (brush.clock*.16+index/count) % 1.
        angle = index*2.4+share*2
        brush.shapes(("smoke", material), lambda: (((0, 0, 0), (.5, .5, .5), material),),
                     (x+spread*share*math.cos(angle), y+height*share, z+spread*share*math.sin(angle)), .5+1.8*share*(1.2-share), angle/math.tau)


def school(brush, center, radius, count, clock, kind=0):
    """Fish which turn together around a place."""
    for index in range(count):
        angle = clock*(1.6/radius)+index*.31
        away = radius*(1+.22*math.sin(index*2.1))
        place = (center[0]+away*math.sin(angle), center[1]+.7*math.sin(index*1.7+clock*.6), center[2]+away*math.cos(angle))
        brush.add(f"fish{kind}{int(clock*7+index) % 4}", place, 1.+.3*(index % 3), (angle/math.tau+.25, 0, 0))


def sweep(brush, place, turn, length=60.):
    """Ray of the lighthouse, which widens."""
    def ray():
        for step in range(12):
            wide = .3+.16*step
            yield (0, 0, 2+length/12*(step+.5)), (wide, wide*.5, length/12*1.02), LAMP
    brush.shapes(("sweep", length), ray, place, 1., turn)


def wheel(brush, index, clock, speed):
    x, z = REGULATORS[index]
    brush.add("tide rotor", (x+.5, DEPTH+6, z+2.5), 1.9, (0, 0, clock*speed % 1.))


def extras(brush, session):
    """Moving parts which show the progress of the story."""
    story, clock, sea = session.world, brush.clock, session.campaign.sea
    x, y, z = brush.position
    playing = session.scene is None

    def close(site, reach=85):
        return math.hypot(x-site[0], z-site[1]) < reach

    if close(LIGHT, 200):
        panes = 3 if past(story, 4, 8) else story.task(4, 8).pressed if story.index == 4 else 0
        lamp = BIG_LIGHT[0]+.5, DRY+23, BIG_LIGHT[1]+.5
        brush.add(f"lens{panes}", lamp, 1.2)
        if past(story, 4, 9) and playing:
            sweep(brush, offset(lamp, (0, 1.8, 0)), clock*.06 % 1.)
    if close(YARD) and story.index == 5 and 3 <= story.step < 7:
        brush.add(f"sub{story.step+1}", (YARD[0]+15.5, sea, YARD[1]+7.5), 1., (.25, 0, 0))
    if close(CITY, 70):
        if story.index == 3 and story.step <= 4:
            shut = story.task(3, 4).hits
            for index, (a, b, c) in enumerate(BREACHES):
                if not (story.step == 4 and shut and shut[index]):
                    bubbles(brush, (CITY[0]+a+.5, RIVERBED+b+.4, CITY[1]+c+.5), 4., 8)
    if close(RIFT, 80):
        for index, (a, c) in enumerate(VENTS):
            smoke(brush, (RIFT[0]+a+.5, RIFT_BED+7, RIFT[1]+c+.5), 13., 9, DARK, 2.6)
        for index in range(6):
            angle = index*1.05
            brush.add("jelly", (RIFT[0]+15*math.sin(angle), RIFT_BED+6+2*math.sin(clock*.5+index), RIFT[1]+11+14*math.cos(angle)), .9)
    if sea > SHALLOWS:
        for a, c in SPRINGS:
            if math.hypot(a-x, c-z) < 60:
                bubbles(brush, (a+.5, elevation(a, c)+2.4, c+.5), 6., 9, .7)
    for index, site in enumerate(REGULATORS):
        if close(site):
            running = past(story, 8, (1, 2, 5)[index])
            wheel(brush, index, clock, (-.10 if story.over else .10) if running else 0.)
    if close(COLONY, 110):
        colony(brush, session, playing)
    if close(LANDING, 110):
        landing(brush, session, playing)
    if y < sea-1 and playing or session.scene:
        for index in range(3):
            a, c = (math.floor(x/42)+index % 2)*42+13*index, (math.floor(z/42)+index//2)*42+11
            bed = session.campaign.height(math.floor(min(max(a, 0), 607)), math.floor(min(max(c, 0), 607)))
            if sea-bed > 6:
                school(brush, (a, min(sea-2.5, bed+4.5+index), c), 4.5+index, 11, clock+index*9, index)
    if sea > SHALLOWS and y > sea-1 and playing:
        for index in range(4):
            angle = clock*.11+index*1.57
            home = min((ISLE, PORT, LIGHT, YARD, COLONY), key=lambda site: math.hypot(site[0]-x, site[1]-z))
            brush.bird((home[0]+(20+index*3)*math.sin(angle), DRY+15+index*2, home[1]+(20+index*3)*math.cos(angle)), angle/math.tau+.25, index)


def colony(brush, session, playing):
    """Boats and people of the floating town."""
    story, sea = session.world, session.campaign.sea
    if story.index < 7 or story.index == 7 and story.step < 1:
        return
    arrived = 3 if story.index > 7 else 1
    if sea > SHALLOWS:
        for index, (a, c, turn) in enumerate(((-13, 5, 0.), (12.4, -4, .5), (-4, 14, .25))[:arrived]):
            if not (story.index == 9 and story.step > 6 or story.over):
                brush.add("skiff", (COLONY[0]+a, sea+.05*math.sin(brush.clock+index), COLONY[1]+c), 1.1, (turn, 0, .01*math.sin(brush.clock*1.1+index)))
    if playing and not story.over:
        homes = [(COLONY[0]+a, DRY, COLONY[1]+c) for a, c in HOMES[:2 if story.index == 7 else 5]]
        for person in session.motion.crowd(brush.ui, "colony", session, homes, 5.).near(brush.position, 60):
            brush.person(person.at, person.gait, person.yaw, person.index % 3, step=person.step)


def quay_level(session):
    """Level of the sliding quays: that of the water, then of the ground."""
    return max(session.campaign.sea, RIVERBED+1.1)


def landing(brush, session, playing):
    story = session.world
    if past(story, 9, 2):
        level = quay_level(session)
        for index, (a, c) in enumerate(QUAYS):
            brush.add("pontoon", (LANDING[0]+a+.5, level, LANDING[1]+c+.5), .98)
            if past(story, 9, 7) and not (session.scene and session.scene[0] == 9):
                brush.add("skiff", (LANDING[0]+a+.5, level, LANDING[1]+c+4.2), 1.1, (.25, 0, 0))
    if story.over and playing:
        homes = [(LANDING[0]+a, RIVERBED+1, LANDING[1]+c) for a, c in STREETS]
        for person in session.motion.crowd(brush.ui, "landing", session, homes, 7.).near(brush.position, 60):
            brush.person(person.at, person.gait, person.yaw, person.index % 3, step=person.step)


def air(brush, session):
    """Bubbles of the diver and wake of the vessel."""
    story, sea = session.world, session.campaign.sea
    x, y, z = session.position
    if session.scene is not None or story.over:
        return
    if session.swimming and y < sea-1.8:
        away = .4 if session.controls.third_person else 1.6
        if brush.clock*.4 % 1. < .5 and sea-y > 2.6:
            bubbles(brush, (x+away*math.sin(session.yaw)+.5*math.cos(session.yaw), y+1.8, z+away*math.cos(session.yaw)-.5*math.sin(session.yaw)),
                    min(3., sea-y-2.2), 5, .3, .4)
    if story.driving and story.rover and abs(session.speed) > 1.2 and y > sea-1.5:
        a, _, b, yaw = story.rover
        sn, cs = math.sin(yaw), math.cos(yaw)
        for step in range(9):
            share = (brush.clock*.7+step/9) % 1.
            for side in (-1, 1):
                back, wide = 2.2+share*7, (.7+share*2.4)*side
                brush.shapes(("wake",), lambda: (((0, 0, 0), (.5, .07, .8), CANVAS),),
                             (a-sn*back+cs*wide, sea+.04, b-cs*back-sn*wide), (1-share)*min(1.2, abs(session.speed)/9), yaw/math.tau)


def explorer(brush, site, level, points, t, pace=1.5, raised=0., variation=0):
    """The player, on the way between places of a site."""
    place, yaw, gait, step = walk([at(site, level, *point) for point in points], t, pace)
    brush.person(place, gait, yaw, variation, raised=raised, step=step)


def diver(brush, points, t, pace=1.6):
    """The player, swimming between places of the world."""
    place, yaw, _, _ = walk(points, t, pace)
    brush.add(f"diver{int(brush.clock*8) % 8}", place, 1., ((yaw-math.pi)/math.tau, 0, 0))
    bubbles(brush, offset(place, (0, .4, 0)), 2.6, 5, .3)


def sail(brush, name, points, t, pace, sea, scale=1.):
    """A vessel under way on the water."""
    place, yaw, _, _ = walk(points, t, pace)
    turn = yaw-math.pi
    brush.add(name, (place[0], sea+.05*math.sin(brush.clock*1.3), place[2]), scale, (turn/math.tau, 0, .008*math.sin(brush.clock)))
    return place, turn


def hologram(brush, place, share):
    """Old map of the continent, drawn by light over the terminal."""
    for index in range(80):
        a, b = index % 10, index//10
        wx, wz = 60+a*54, 60+b*68
        height = max(0., (elevation(wx, wz)-26)/60)
        if index/80 < share:
            tall = round(.08+.9*height, 2)
            brush.shapes(("holo", tall), lambda: (((0, tall/2, 0), (.24, tall, .24), GLOW),),
                         (place[0]+(a-4.5)*.28, place[1], place[2]+(b-3.5)*.28))


def closing(session, brush, index, t, puff):
    """Effects of a mission ending. `puff` adds a cloud of grains."""
    clock, sea = brush.clock, session.campaign.sea
    if index == 0:
        explorer(brush, CAMP, DRY, ((7, 0, 7), (3.8, 0, 3.4)), t, 1.2, wave(t-5))
        puff("camp", "fire", at(CAMP, DRY, 2.5, .3, 2.5), LAMP)
        puff("camp", "sparks", at(CAMP, DRY, 2.5, .8, 2.5), LAMP)
        puff("smoke", "smoke", at(CAMP, DRY, 2.5, 1.2, 2.5), HULL, .35)
    elif index == 1:
        explorer(brush, PORT, DRY, ((12, 0, 14), (22, 0, 8)), t, 1.5, wave(t-5.6))
        lit = ease((t-1)/1)
        lamp = at(PORT, DRY, 4.5, 7.6, 20.5)
        puff("lamp", "sparks", lamp, LAMP, lit*(1-ease((t-3)/1)))
        for step in range(3):
            sail(brush, "skiff", (at(PORT, DRY, 58+step*9, 0, -34), at(PORT, DRY, 44+step*9, 0, 30)), t+step*4, 1.6, sea, 1.3)
    elif index == 2:
        diver(brush, (at(CITY, RIVERBED, -3, 5, 34), at(CITY, RIVERBED, -1, 6, 12)), t)
        school(brush, at(CITY, RIVERBED, 2, 9, 4), 5., 14, clock)
        school(brush, at(CITY, RIVERBED, -10, 13, -4), 7., 14, clock, 1)
        for step in range(6):
            puff(f"mist{step}", "motes", at(CITY, RIVERBED, step*6-15, 3, 6-step*3), BUBBLE)
    elif index == 3:
        explorer(brush, CITY, RIVERBED+1, ((-20.5, 0, -1), (-24, 0, -4.5)), t, 1., wave(t-3)*.4)
        for step, (a, c) in enumerate(((-6, 6), (6, 6), (5, 26), (6, -6), (-6, -6), (5, -16), (-5, -16))):
            lit = ease((t-3.6-step*.5)/.4)
            if lit > 0:
                brush.shapes(("street lamp",), lambda: (((0, 0, 0), (1.3, 1.3, 1.3), LAMP),), at(CITY, RIVERBED, a+.5, 5.5, c+.5), lit)
                puff(f"lamp{step}", "motes", at(CITY, RIVERBED, a+.5, 5.5, c+.5), LAMP, lit)
        school(brush, at(CITY, RIVERBED, 4, 10, 2), 6., 12, clock, 2)
    elif index == 4:
        explorer(brush, LIGHT, DRY, ((9, 0, 2), (4, 0, 0)), t, 1.2, wave(t-5))
        lamp = at(LIGHT, DRY, -.5, 24.8, -12.5)
        puff("lens", "sparks", lamp, LAMP, ease((t-1.4)/.4)*(1-ease((t-4)/1)))
        if t > 1.8:
            sweep(brush, lamp, .30+.055*(t-1.8), 90.)
        sail(brush, "skiff", (at(LIGHT, DRY, -50, 0, 30), at(LIGHT, DRY, 30, 0, 44)), t, 3., sea, 1.4)
    elif index == 5:
        share = ease((t-1)/8)
        place = mix(at(YARD, DRY, 15.5, -.4, 7.5), at(YARD, DRY, 74, -11, 7.5), share)
        brush.add("sub7", place, 1., (.25, .012*ease((t-3)/2), 0))
        puff("bow", "splash", offset(place, (3, .6, 0)), CANVAS, ease((t-.6)/.5)*(1-ease((t-4)/1)))
        if place[1] < sea-1.5:
            bubbles(brush, place, sea-place[1], 14, 1.4)
        if t > 5:
            for step in range(3):
                ripple(brush, place, 1+((t-5)*4+step*3) % 9, GLOW, 40)
        explorer(brush, YARD, DRY, ((6, 0, 5), (6, 0, 9)), t, 1.2, wave(t-1.5), 1)
    elif index == 6:
        explorer(brush, RIFT, RIFT_BED+1, ((-3.4, 0, -9), (-2, 0, -10.8)), t, 1., wave(t-6)*.5)
        hologram(brush, at(RIFT, RIFT_BED+1, .5, 1.5, -12.6), ease((t-1)/3.5))
        puff("map", "motes", at(RIFT, RIFT_BED+1, .5, 1.2, -12.6), GLOW)
    elif index == 7:
        explorer(brush, COLONY, DRY, ((5, 0, 8), (1, 0, 4)), t, 1.2, wave(t-3.6))
        for step in range(7):
            angle = math.tau*step/7
            explorer(brush, COLONY, DRY, ((9*math.sin(angle), 0, 5+4.4*math.cos(angle)), (3.4*math.sin(angle), 0, 4+2.6*math.cos(angle))), t-.3*step,
                     1.3, wave(t-4-step*.15), step % 3)
        for step, (a, c) in enumerate(((-25, 0), (25, 0), (0, 25), (0, -9))):
            high = 4.6*ease((t-3-step*.6)/1.6)
            brush.shapes(("town pole",), lambda: (((0, 2.8, 0), (.12, 5.6, .12), BRONZE),), at(COLONY, DRY, a, 0, c))
            for piece in range(6):
                brush.shapes(("town flag", step), lambda: (((0, 0, 0), (.36, 1., .05), (RED, LAMP, GLOW, CANVAS)[step]),),
                             at(COLONY, DRY, a+.25+piece*.33, .7+high+.1*math.sin(clock*5-piece), c+.12*math.sin(clock*6-piece)))
        for step in range(3):
            sail(brush, "skiff", (at(COLONY, DRY, -52+step*8, 0, 50+step*7), at(COLONY, DRY, -14+step*5, 0, 13+step*4)), t, 4.2, sea, 1.1)
    elif index == 8:
        diver(brush, (at(REGULATORS[2], DEPTH, 7, 7, 12), at(REGULATORS[2], DEPTH, 2, 4, 3)), t)
        for step in range(5):
            bubbles(brush, at(REGULATORS[2], DEPTH, step*2-4, 8, 4), 8., 7, 1.)
        hologram(brush, at(REGULATORS[2], DEPTH+1, .5, 1.4, -11.4), ease((t-4.4)/3))
        explorer(brush, REGULATORS[2], DEPTH+1, ((3, 0, -9), (2.2, 0, -10.4)), t-4.4, 1., wave(t-7))


def camera(session, eye):
    """Keep the camera above the ground, and out of the skin of the water."""
    x, y, z = eye
    solid, sea = session.campaign.solid, session.campaign.sea
    for _ in range(40):
        if not any(solid(math.floor(x+a), math.floor(y+b), math.floor(z+c)) for a in (-.3, .3) for b in (-.4, .3) for c in (-.3, .3)):
            break
        y += .5
    return x, sea+math.copysign(.35, y-sea) if abs(y-sea) < .35 else y, z


def play(ui, session, index, t):
    """Draw one frame of a mission ending. Return its length."""
    position = session.position
    if index == 9 and session.world.over:
        # The game resumes on the old square, beside the vehicle found on the way.
        position, session.yaw = [LANDING[0]+.5, RIVERBED+1., LANDING[1]+9.5], math.pi
        session.world.driving = False
        session.world.rover = [LANDING[0]+4.5, RIVERBED+1., LANDING[1]+9.5, math.pi/2]
        session.world.charge = 100.
    try:
        return finale(ui, session, t) if index == 9 else ending(ui, session, index, t)
    finally:
        session.position = position


def ending(ui, session, index, t):
    text, site, level, shots = CLOSINGS[index]
    shots = [(end, [at(site, level, *eye) for eye in eyes], [at(site, level, *focus) for focus in focuses], angle)
             for end, eyes, focuses, angle in shots]
    last = length = shots[-1][0]
    flag = session.flags.cells(session).get(index)
    if flag:
        length = last+SALUTE
        shots.append(salute(session.campaign.solid, flag, length))
    eye, focus, angle = film(shots, t)
    eye = camera(session, eye)
    session.climate = session.campaign.climate = session.plot.climate(session.world)
    session.position = list(focus)
    params = session.light(eye)
    brush = session.brush(ui, params, focus)
    draws = session.landscape(ui, focus, params, brush, 3.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    closing(session, brush, index, t, puff)
    if flag and t > last:
        x, y, z = flag
        place, yaw, gait, step = walk(((x-2.5, y, z+2.5), (x-.7, y, z+1.4)), t-last, 1.6)
        brush.person(place, gait, yaw, raised=wave(t-last-1.5), step=step)
        puff("flag", "motes", (x+.5, y+3.5, z+.5), CANVAS, 1-ease((t-last-2)/1.5))
    draws.extend(session.flags.draws(ui, session, focus))
    session.render(ui, draws+brush.draws, eye, focus, params, 750, angle, 300.)
    caption(ui, text)
    return length


def finale(ui, session, t):
    """The return of the continent: the wheels turn back, the sea falls, the boats land, people walk on the avenue."""
    street = RIVERBED+1
    fall = ease((t-13)/24)
    session.climate = session.campaign.climate = .985*fall
    sea = session.campaign.sea
    station = REGULATORS[2]
    if t < 4:
        share = ease(t/4)
        eye = mix(at(station, DEPTH+1, 4.4, 2.8, -8.2), at(station, DEPTH+1, 2.4, 2.4, -9.4), share)
        focus, angle = at(station, DEPTH+1, 0, 1.8, -14), 60
    elif t < 12:
        site = REGULATORS[2 if t < 8 else 1]
        share = ease((t-4)/4 if t < 8 else (t-8)/4)
        eye, focus, angle = at(site, DEPTH+1, 11-4*share, 3+1.4*share, 16-3*share), at(site, DEPTH+1, 0, 5, 2), 62
    elif t < 25:
        share = ease((t-12)/13)
        eye = mix(at(CITY, DRY, 58, 17, 62), at(CITY, DRY, 8, 13, 66), share)
        focus, angle = mix(at(CITY, DRY, 4, 0, -4), at(CITY, DRY, 0, -5, -6), share), 62
    elif t < 38:
        share = ease((t-25)/13)
        eye = mix(at(LANDING, DRY, -52, 14, 50), at(LANDING, street, -12, 5, 30), share)
        focus, angle = mix(at(LANDING, DRY, 2, -8, 0), at(LANDING, street, 6, 4, -10), share), 62
    elif t < 52:
        share = ease((t-38)/14)
        eye = mix(at(LANDING, street, 24, 9, 34), at(LANDING, street, 15, 4.4, 27), share)
        focus, angle = mix(at(LANDING, street, -20, 1, 52), at(LANDING, street, -3, 1.4, 9), share), 60
    elif t < 61:                 # their faces, with the boats behind them
        share = ease((t-52)/8)
        eye, focus = mix(at(LANDING, street, 9, 4.4, -11), at(LANDING, street, 6, 3.2, -8), share), at(LANDING, street, 0, 2.4, 4)
        angle = 60
    else:
        high = ease((t-61)/9)
        eye = mix(at(LANDING, street, 10, 8., 24), at(LANDING, street, 15, 22, 38), high)
        focus, angle = mix(at(LANDING, street, 0, 3., 1), at(LANDING, street, 0, 17, -36), high), 62
    eye = camera(session, eye)
    params = session.light(eye)
    brush = session.brush(ui, params, focus)
    session.position = list(focus)
    draws = session.landscape(ui, focus, params, brush, 8.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    if t < 4:
        explorer(brush, station, DEPTH+1, ((3, 0, -10), (1.4, 0, -11.8)), t, 1.2, wave(t-1.6)*.7)
        sign = "plus" if t < 2.4 else "minus"
        for cell, name in (((station[0], DEPTH+1, station[1]-13), sign),):
            brush.symbol(cell, 2.3, name, gold=t >= 2.4)
        puff("panel", "sparks", at(station, DEPTH+1, .5, 2.2, -12.4), LAMP, ease((t-2.3)/.2)*(1-ease((t-3.4)/.4)))
    elif t < 12:
        site = REGULATORS[2 if t < 8 else 1]
        for step in range(7):
            bubbles(brush, at(site, DEPTH, step*2-6, 1, 5), 14., 9, 1.6)
        puff("rotor", "blast", at(site, DEPTH, .5, 6, 3), BUBBLE, .7)
        school(brush, at(site, DEPTH, 6, 9, 6), 5., 10, brush.clock)
    elif t < 25:
        for step, (a, c) in enumerate(((18, -11), (31, -24), (0, -25), (19, 11), (-20, 18), (9, 36), (-22, -25), (30, 10))):
            strength = ease((t-15-step*.4)/1)*(1-ease((t-24)/1))
            puff(f"fall{step}", "splash", at(CITY, sea, a, .3, c), CANVAS, strength)
    elif t < 38:
        for step, (a, c) in enumerate(((-22, 10), (4, -16), (21, 10))):
            brush.shapes(("shore lamp",), lambda: (((0, 0, 0), (.8, .8, .8), LAMP),), at(LANDING, street, a+.5, 2., c+.5))
            puff(f"beacon{step}", "motes", at(LANDING, street, a+.5, 2.4, c+.5), LAMP, ease((t-29-step)/1))
        for step in range(8):
            angle = math.tau*step/8
            puff(f"ebb{step}", "splash", at(LANDING, max(sea, street), 27*math.sin(angle), .2, 24*math.cos(angle)), CANVAS, .8*(1-ease((t-36)/1.5)))
    else:
        # The hulls slide on the wet sand, up to the avenue.
        for step in range(3):
            points = [at(LANDING, street, *point) for point in ((-34+step*18, 0, 64+step*5), (-9+step*9, 0, 15+step % 2*3))]
            place, yaw, _, moving = walk(points, t-38, 5.2-step*.3)
            brush.add("shuttle4" if step == 1 else "skiff", (place[0], street+.42, place[2]), 1.1, ((yaw-math.pi)/math.tau, 0, 0))
            if moving:
                puff(f"slide{step}", "dust", offset(place, (0, .2, 1.5)), SAND, .8)
        for step in range(9):
            a = -4+step
            start = (-9+step//3*9+.8, 0, 13.5+step % 3)
            goal = (a*1.1, 0, 5.2+abs(a)*.35)
            if t > 47+step*.3:
                explorer(brush, LANDING, street, (start, goal), t-47.5-step*.3, 1.7, wave(t-60-step*.12), step % 3)
        if t > 52:
            planted = ease((t-56)/1.2)
            pole = at(LANDING, street, 0, 0, 2.5)
            explorer(brush, LANDING, street, ((2, 0, 13), (.9, 0, 3.4)), t-49.5, 1.7, planted*.35+wave(t-60)*.4)
            if planted:
                brush.shapes(("last pole",), lambda: (((0, 2.8, 0), (.14, 5.6, .14), BRONZE), ((0, 5.7, 0), (.3, .3, .3), LAMP)),
                             offset(pole, (0, 1.4*(1-planted), 0)))
                for piece in range(8):
                    brush.shapes(("last flag",), lambda: (((0, 0, 0), (.36, 1.4, .05), GLOW), ((0, .1, 0), (.38, .4, .06), CANVAS)),
                                 offset(pole, (.28+piece*.33, 4.6+.12*math.sin(brush.clock*5-piece), .14*math.sin(brush.clock*6-piece))))
                puff("planted", "dust", pole, SAND, 1-ease((t-57)/1))
        for step in range(5):
            angle = brush.clock*.2+step*1.25
            brush.bird(at(LANDING, street, 16*math.sin(angle), 14+step*2, 14*math.cos(angle)-6), angle/math.tau+.25, step)
    session.render(ui, draws+brush.draws, eye, focus, params, 750, angle, 300.)
    caption(ui, next(text for end, text in FINALE_CAPTIONS if t < end or end == FINALE))
    return FINALE
