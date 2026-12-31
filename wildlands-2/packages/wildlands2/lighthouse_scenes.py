"""Living lights, lifts, closing scenes and finale of the sixth campaign."""

import math

from .ascent import RIDES
from .finale import ease, mix, offset
from .lighthouse import (BEACONS, CRYSTAL, FOREST, HIGH, KEEP, LANTERN, LAST, MINE, OBSERVATORY, REFUGE, SKY, SUMMIT,
                         TOWER, TOWERS, VAULT, VILLAGE, WORKS, elevation)
from .lighthouse_puzzles import beam, ring, shadow
from .line import stage
from .orma_scenes import caption
from .staging import film, salute, walk, wave
from .voxels import BULB, CLOTHING, DARK, FRAME, GROUND, VIOLET

FINALE, SALUTE = 60., 4.5
PLACES = (REFUGE, VILLAGE, MINE, TOWERS, FOREST, OBSERVATORY, WORKS, KEEP, VAULT, LAST)
LEVELS = {KEEP: SKY, VAULT: HIGH, OBSERVATORY: elevation(*OBSERVATORY)}
CLOSINGS = (
    ("The gates open: a light came from the road", VILLAGE, (
        (4.5, ((-32, 3., -16.5), (-30, 2.6, -16)), ((-20, 1.6, -15.5), (-18, 1.6, -14.5)), 60),
        (9.5, ((-13, 7.4, -9), (-10, 5.6, -8)), ((-2, 2, -1), (0, 2, 1)), 62))),
    ("No house is dark any more", VILLAGE, (
        (4.5, ((6, 3., 10), (3, 2.6, 12)), ((-8, 2, -4), (-6, 2, 0)), 62),
        (9.5, ((14, 13, 22), (4, 16, 25)), ((-2, 1, 2), (-2, 1, 0)), 64))),
    ("The hill remembers what it was hiding", MINE, (
        (5., ((-38, 2.2, 1), (-43, 2.4, 0)), ((-52, 2, 0), (-60, 2, 0)), 66),
        (10., ((-36, 27, 12), (-44, 26, 14)), ((-62, 20, 0), (-62, 22, 0)), 62))),
    ("Three towers answer each other", TOWERS, (
        (5., ((-26, 14, 24), (-14, 17, 28)), ((6, 12, -20), (6, 13, -20)), 66),
        (11., ((-6, 24, 30), (14, 28, 26)), ((40, 12, 10), (70, 10, 40)), 66))),
    ("The shadows were only afraid", FOREST, (
        (5., ((8, 3., 24), (10, 2.6, 21)), ((18, 2, 14), (18, 2.4, 14)), 60),
        (11., ((14, 8, 24), (2, 12, 20)), ((16, 2, 2), (8, 3, -4)), 64))),
    ("The machine dreams of a light it has never seen", OBSERVATORY, (
        (5., ((5., 3., -9.4), (4.2, 2.6, -8.4)), ((.5, 3.4, -14), (.5, 4.8, -13)), 66),
        (11., ((3.4, 2.6, -8), (.4, 2.8, -6.6)), ((.5, 5., -12.4), (.5, 5.2, -12.4)), 66))),
    ("The eye of glass goes up to the clouds", WORKS, (
        (5., ((-12, 3., 22), (-13, 4, 20)), ((-20, 3, 15), (-20, 8, 15)), 62),
        (11., ((-8, 8, 26), (-13, 22, 23)), ((-20, 13, 13), (-20, 44, 7)), 60))),
    ("The fortress opens its hands", KEEP, (
        (5., ((10, 5, 13), (6, 6, 15)), ((-2, 3, 0), (-2, 8, 0)), 64),
        (11., ((-30, 22, 40), (-14, 28, 46)), ((-6, 2, 0), (-30, 10, -6)), 66))),
    ("Something golden stirs under the horizon", VAULT, (
        (5., ((14, 6, 14), (10, 7, 16)), ((0, 6, 0), (0, 8, 0)), 66),
        (11., ((19, 5, 14), (17, 4, 12.6)), ((-20, 8, -15), (-20, 8, -15)), 62))),
)
CAPTIONS = ((8, "The core beats, and the great lens opens"), (20, "Every lamp you have lit watches the ray go by"),
            (35, "The stars grow pale, one after the other"), (48, "So these were the colours of the world"),
            (FINALE, "So that was it, then: the day."))
FLIGHT = ((13., ((262, 104, 236), (232, 92, 230)), ((222, 66, 200), (210, 64, 196))),
          (16.5, ((268, 100, 142), (300, 96, 148)), ((300, 74, 106), (340, 72, 100))),
          (20., ((436, 122, 300), (420, 128, 330)), ((366, 92, 346), (354, 100, 344))))
SUNRISE = -.7947, -.6070     # direction in which the sun comes up
# Lamps which hang between the houses of the village, once lit: ends from its site.
STRINGS = ((-14, -1, 1, 0), (-14, 8, -1, 1), (1, 0, 13, 7), (-4, -12, 0, -1), (12, -9, 1, -1))


def at(site, x, y, z):
    """Place at an offset from a site, whose heights start at its ground."""
    return site[0]+x, LEVELS.get(site, GROUND)+1+y, site[1]+z


def top(index):
    x, z = BEACONS[index]
    return x+.5, GROUND+15.5, z+.5


CROWN = TOWER[0]+.5, SUMMIT+3.6, TOWER[1]+.5


def mechanism(brush, story, clock, turning, force=0.):
    """Rings and discs of the sky, over the middle of the hall."""
    x, y, z = VAULT[0]+.5, HIGH+12., VAULT[1]+.5
    if turning:
        brush.loop("rings", (x, y, z), min(.8, .5+.08*turning), 70)
    for index, (tilt, speed) in enumerate(((.03, .012), (.11, -.02), (.2, .031))):
        brush.add(f"ring{index}", (x, y, z), 1., ((clock*speed*turning+index*.17) % 1., tilt, 0))
    if story.index > 8 or stage(story, 8, 7):
        angle = clock*.05*turning+2.
        brush.add("moon disc", (x+13*math.sin(angle), y-2, z+13*math.cos(angle)), 2., (angle/math.tau, 0, 0))
    brush.add("solar core", (x, y, z), 1.4+.8*force, (clock*.03 % 1., 0, 0)) if story.index == 8 and not stage(story, 8, 8) else None


def garlands(brush):
    """Lamps on ropes between the houses."""
    for number, (a, c, b, d) in enumerate(STRINGS):
        count = 6
        for step in range(count+1):
            share = step/count
            place = at(VILLAGE, a+(b-a)*share+.5, 4.2-1.1*4*share*(1-share)*.6, c+(d-c)*share+.5)
            brush.shapes(("garland",), lambda: (((0, 0, 0), (.2, .26, .2), LANTERN), ((0, .18, 0), (.1, .1, .1), FRAME)),
                         place, 1.+.12*math.sin(brush.clock*2+step+number))


def flies(brush, center, count, radius):
    """Fireflies around a place."""
    for index in range(count):
        a = brush.clock*(.21+.05*(index % 4))+index*2.4
        x, z = center[0]+radius*math.sin(a+index)*(.4+.6*(index % 5)/4), center[2]+radius*math.cos(a*.8+index*1.7)
        brush.shapes(("firefly",), lambda: (((0, 0, 0), (.09, .09, .09), LANTERN),),
                     (x, elevation(math.floor(x), math.floor(z))+2.+.8*math.sin(a*2.3), z), .6+.6*max(0., math.sin(a*3+index)))


def extras(brush, session):
    """What lives and shines in the land, and shows what the player has mended."""
    story, clock = session.world, brush.clock
    x, y, z = brush.position
    index, scene = story.index, session.scene[0] if session.scene else None
    day = session.climate > .5

    def close(site, reach=100):
        return math.hypot(x-site[0], z-site[1]) < reach

    for name, ride in RIDES.items():
        if ride.ready(story) or scene == ride.since[0]:
            share = session.cabins[name]
            place = ride.place(share)
            if math.hypot(place[0]-x, place[2]-z) < 150:
                brush.add(ride.model, place)
            if story.riding == name:
                if ride.model == "cage":
                    brush.loop("gears", place, .22, 30)
                else:
                    brush.loop("glow", place, .45, 12)
    # Rays between what has been joined.
    if index > 3 or stage(story, 3, 8):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            beam(brush, top(a), top(b))
        if index > 3:
            beam(brush, top(2), at(FOREST, 18, 6, 18))
    if index > 7 and close(KEEP, 260):
        beam(brush, at(KEEP, .5, 2, .5), (VAULT[0]+.5, HIGH+12., VAULT[1]+.5))
    if index > 9 or stage(story, 9, 3):
        for number in range(3):
            beam(brush, top(number), CROWN)
        beam(brush, (KEEP[0]+.5, SKY+8., KEEP[1]+.5), CROWN)
    if index > 9 or stage(story, 9, 1):
        brush.loop("glow", CROWN, .5, 30)
        brush.add("solar core", CROWN, 1.5+.12*math.sin(clock*2), (clock*.05 % 1., 0, 0))
    if index > 9:
        beam(brush, CROWN, offset(CROWN, (0, 170, 0)), 2.)
    if close(VAULT, 140) and y > GROUND+20:
        mechanism(brush, story, clock, 1. if index > 8 or stage(story, 8, 2) else 0.)
    if stage(story, 5, 2) and close(OBSERVATORY):
        brush.add("telescope", at(OBSERVATORY, .5, 0, -13.5))
    if index == 2 and story.step == 4 and scene is None:     # crystals still in the rock: slow ones, then quick ones
        task = story.current
        left = [number for number, cell in enumerate(task.cells(story)) if not task.hits[number]]
        if left:
            number = min(left, key=lambda number: math.dist(task.cells(story)[number], (x, y, z)))
            ring(brush, task.cells(story)[number], 2 if number < 4 else 5)
    # The village comes back to life.
    if close(VILLAGE):
        if index > 1:
            garlands(brush)
        for number in range(min(5, 1+index//2)):
            angle = clock*(.05+.011*number)+number*1.9
            radius = 5.5+1.3*number
            place = at(VILLAGE, radius*math.sin(angle)+.5, 0, radius*math.cos(angle)+.5)
            cell = math.floor(place[0]), math.floor(place[1]), math.floor(place[2])
            if scene is None and not session.campaign.solid(*cell):
                brush.person(place, .06*math.sin(clock*6+number), angle+math.pi/2+math.pi, number % 3, step=.45*math.sin(clock*6+number))
    # Shadows on the edge of the light: they come closer to no one.
    if scene is None and not day and (close(FOREST, 75) or 0 < index < 5 and y < GROUND+20):
        for number in range(6 if close(FOREST, 75) else 2):
            angle = number*1.05+.25*math.sin(clock*.11+number)
            far = 17+4*math.sin(clock*.23+number*2.1)
            a, c = x+far*math.sin(angle), z+far*math.cos(angle)
            level = elevation(math.floor(a), math.floor(c))
            if abs(level-GROUND) < 14 and session.campaign.block(math.floor(a), level+1, math.floor(c)) is None:
                shadow(brush, (a, level+1, c), angle, number)
    if index > 4 and close(FOREST, 80) or index and not day and y < GROUND+30:
        flies(brush, brush.position, 14 if close(FOREST, 80) else 5, 13)
    if day:
        for number in range(6):
            angle = clock*.17+number*1.05
            brush.bird((x+24*math.sin(angle), max(y, GROUND)+13+number*1.6, z+24*math.cos(angle)), angle/math.tau+.25, number)


def air(brush, session):
    """Motes of light in the forest and in the mine."""
    if session.scene is None and 40 < math.hypot(brush.position[0]-FOREST[0], brush.position[2]-FOREST[1]):
        return
    brush.draws.extend(session.stage.cloud(brush.ui, session.finale_meshes, "forest", "motes", brush.position, BULB, brush.params, .5))


def explorer(brush, place, points, t, pace=1.5, raised=0., variation=0):
    """A person on the way between points given to `place`."""
    spot, yaw, gait, step = walk([place(*point) for point in points], t, pace)
    brush.person(spot, gait, yaw, variation, raised=raised, step=step)


def model_of_dawn(brush, center, share):
    """Black and gold drawing of a sunrise, projected in the dark. It shows none of the true colours."""
    x, y, z = center
    brush.shapes(("projection",), lambda: (((0, 0, 0), (7., 4., .08), DARK), ((0, -.8, .08), (6.4, .06, .06), LANTERN)), (x, y, z))
    high = -.8+1.9*share
    for step in range(16):
        angle = math.tau*step/16
        a, b = .62*math.sin(angle), high+.62*math.cos(angle)
        if b > -.8:
            brush.shapes(("trait",), lambda: (((0, 0, 0), (.16, .16, .06), LANTERN),), (x+a, y+b, z+.1))
        a, b = (1.1+.15*math.sin(brush.clock*2+step))*math.sin(angle), high+1.1*math.cos(angle)
        if b > -.8 and share > .5:
            brush.shapes(("trait",), lambda: (((0, 0, 0), (.16, .16, .06), LANTERN),), (x+a, y+b, z+.1), .7)


def closing(session, brush, index, t, puff):
    """Effects of a mission ending. `puff` adds a cloud of grains."""
    site = CLOSINGS[index][1]
    clock = brush.clock

    def here(x, y, z):
        return at(site, x, y, z)

    if index == 0:
        for step, side in enumerate((-1, 1)):            # leaves of the gate
            brush.shapes(("gate leaf",), lambda: (((1.6, 1.4, 0), (3.1, 2.8, .2), FRAME), ((1.6, 1.4, .1), (2.6, .2, .1), LANTERN)),
                         here(-22+2.7*side, 0, -15.5-3.3*side), 1., .10+.25*step*2+side*.22*ease((t-1)/2.4))
        explorer(brush, here, ((-28, 0, -20.5), (-19, 0, -15)), t, 1.7, wave(t-6))
        for step, (a, c) in enumerate(((-12, -7), (-11, -10), (-9, -6))):
            explorer(brush, here, ((a+10, 0, c+9), (a+6, 0, c+5)), t-3.5-step*.5, 1., wave(t-6.4-step*.3), step)
        puff("welcome", "motes", here(-17, 1.5, -17), LANTERN, ease((t-1)/1.5))
    elif index == 1:
        garlands(brush)
        for step, (a, c) in enumerate(((-8, 0), (-8, 8), (8, 7), (-1, -8), (0, 24))):
            puff(f"lamp{step}", "motes", here(a, 2.6, c), LANTERN, ease((t-.8-step*.6)/.8))
        for step, (a, c) in enumerate(((-13, -2), (-13, 8), (12, 8))):
            explorer(brush, here, ((a, 0, c), (a*.45, 0, c*.5+1.5)), t-1-step*.4, 1.2, wave(t-6), step)
    elif index == 2:
        for step in range(5):
            force = max(0., math.sin(clock*2-step*.9))
            puff(f"vein{step}", "motes", here(-40-step*5, 1.8, (-1.4, 1.4)[step % 2]), CRYSTAL if step % 2 else VIOLET, .3+.7*force)
        if t > 5:
            session.cabins["pit"] = ease((t-5)/4)
            place = RIDES["pit"].place(session.cabins["pit"])
            brush.add("great crystal", offset(place, (0, .3, 0)), 1., (clock*.04 % 1., 0, 0))
            puff("crystal", "motes", offset(place, (0, 1.4, 0)), CRYSTAL)
        explorer(brush, here, ((-41, 0, 1), (-50, 0, 1)), t, 1.4)
    elif index == 3:
        if t > 5:
            share = ease((t-5)/3.5)
            end = at(FOREST, 18, 6, 18)
            beam(brush, top(2), mix(top(2), end, share))
            puff("arrival", "sparks", mix(top(2), end, share), LANTERN)
        for number in range(3):
            puff(f"tower{number}", "motes", top(number), LANTERN, ease((t-number)/1))
    elif index == 4:
        flies(brush, here(16, 1, 6), 40, 16)
        for step in range(5):                             # the shadows bow, then leave
            angle = step*1.25
            shadow(brush, here(16+(6+max(0, t-6)*.8)*math.sin(angle), 0, 14+(6+max(0, t-6)*.8)*math.cos(angle)), angle, step, .9)
        puff("tree", "motes", here(18.5, 3, 18.5), BULB, ease(t/2))
        explorer(brush, here, ((12, 0, 20), (16, 0, 18)), t, 1.2, wave(t-4))
    elif index == 5:
        brush.add("telescope", here(.5, 0, -13.5))
        share = ease((t-2.5)/5)
        model_of_dawn(brush, here(.5, 5.4, -12), share)
        puff("projection", "motes", here(.5, 5, -11), LANTERN, share)
        explorer(brush, here, ((-3.6, 0, -8.6), (-2.4, 0, -10.6)), t, .7, wave(t-7)*.7)
    elif index == 6:
        high = 1.5+44*ease((t-1.5)/9.5)**1.4
        brush.add("bare lens", here(-20, high, 15-8*ease((t-4)/7)), 1., (clock*.06 % 1., 0, 0))
        puff("lens", "motes", here(-20, high, 15-8*ease((t-4)/7)), CRYSTAL)
        explorer(brush, here, ((-15, 0, 20), (-17, 0, 17)), t, 1., wave(t-4))
    elif index == 7:
        for step, (a, c) in enumerate(((0, 0), (0, 30), (30, 0), (-30, 0))):
            share = ease((t-1.2-step*.7)/1.6)
            if share > .02:
                beam(brush, here(a+.5, 0, c+.5), here(a+.5, 60*share, c+.5), 1.6)
            puff(f"column{step}", "sparks", here(a+.5, .4, c+.5), LANTERN, share)
        brush.add("light cabin", mix(here(-36.5, 0, .5), RIDES["ferry"].place(.4), ease((t-6)/5)))
        explorer(brush, here, ((6, 0, 7), (3, 0, 4)), t, 1., wave(t-3.4))
    elif index == 8:
        force = ease((t-5)/1.8)*(1-ease((t-8.6)/2.2))
        mechanism(brush, session.world, clock, 1.+4*force, force)
        puff("rings", "motes", here(.5, 11, .5), LANTERN, .4+.6*force)
        explorer(brush, here, ((16, 0, 13), (13, 0, 10.5)), t, .8)


def camera(session, eye):
    """Keep the camera above the ground, except in the mine."""
    x, y, z = eye
    a, c = math.floor(x), math.floor(z)
    if y > GROUND+40 or session.campaign.block(a, math.floor(y), c) is None and y > elevation(a, c)+1 or session.scene and session.scene[0] == 2 and session.scene[1] < 5:
        return eye
    return x, max(y, elevation(a, c)+2.4), z


def play(ui, session, index, t):
    """Draw one frame of a mission ending. Return its length."""
    position, climate, cabins = session.position, session.climate, dict(session.cabins)
    try:
        return finale(ui, session, t) if index == 9 else ending(ui, session, index, t)
    finally:
        session.position, session.cabins = position, cabins
        if index < 9:
            session.climate = climate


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
    session.climate = hours(index)
    if index == 8:                           # a first golden pulse, which falls back into the night
        session.climate += .22*ease((t-5)/2)*(1-ease((t-8.4)/2.4))
    session.campaign.climate = session.climate
    session.position = list(focus)
    params = session.light(focus)
    brush = session.brush(ui, params, focus)
    draws = session.landscape(ui, focus, params, brush, 3.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    closing(session, brush, index, t, puff)
    if flag and t > last:
        x, y, z = flag
        place, yaw, gait, step = walk(((x-2.5, y, z+2.5), (x-.7, y, z+1.4)), t-last, 1.6)
        brush.person(place, gait, yaw, raised=wave(t-last-1.5), step=step)
        puff("flag", "motes", (x+.5, y+3.5, z+.5), LANTERN, 1-ease((t-last-2)/1.5))
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, angle)
    caption(ui, text)
    return length


def hours(index):
    """Hour of the long night during a mission."""
    return .02+.012*index


def finale(ui, session, t):
    """The ray crosses the sky, the stars go out, the sun rises: the village looks at its first morning."""
    clock = ui.time()
    session.climate = hours(9)+.27*ease((t-18)/16)+.44*ease((t-33)/17)+.08*ease((t-49)/9)
    session.campaign.climate = session.climate
    a, c = SUNRISE
    if t < 8:
        angle = 2.2+t*.09
        far = 13+t*1.7
        eye = offset(CROWN, (far*math.sin(angle), 1.5+t*.5, far*math.cos(angle)))
        focus, fov = offset(CROWN, (0, .4+7*ease((t-3)/5), 0)), 64
    elif t < 20:
        eye, focus, fov = film([(end-8, eyes, focuses, 62) for end, eyes, focuses in FLIGHT], t-8)
    elif t < 35:
        # Behind the lighthouse, towards the place where the sun will come up.
        share = ease((t-20)/15)
        far = 62-14*share
        eye = offset(CROWN, (-a*far+9-5*share, 9-6*share, -c*far))
        focus, fov = offset(CROWN, (a*60, 5+3*share, c*60)), 62
    elif t < 48:
        share = ease((t-35)/13)
        eye = mix((LAST[0]+70, 98, LAST[1]+66), (LAST[0]+44, 88, LAST[1]+78), share)
        focus, fov = mix((LAST[0]-60, 92, LAST[1]-40), (LAST[0]-30, 78, LAST[1]-30), share), 64
    else:
        share = ease((t-48)/9)
        eye = at(VILLAGE, 12.5-2*share, 4.6-1.4*share, 14.5-3*share)
        focus, fov = at(VILLAGE, -8, 4.4+.8*share, -6), 64
    session.position = list(focus)
    params = session.light(focus)
    brush = session.brush(ui, params, focus)
    draws = session.landscape(ui, focus, params, brush, 8.)

    def puff(name, kind, place, material, strength=1., drift=(0., 0., 0.)):
        draws.extend(session.stage.cloud(ui, session.finale_meshes, name, kind, place, material, params, strength, drift))

    risen = ease((t-2.5)/4)
    if t < 48:
        brush.add("bare lens", offset(CROWN, (0, 4.6, 0)), 1.2, (0, .25, 0)) if t < 20 else None
        beam(brush, CROWN, offset(CROWN, (0, 6+160*risen, 0)), 2.)
    if t < 8:
        puff("core", "motes", CROWN, LANTERN, ease(t/2))
        puff("pulse", "sparks", CROWN, LANTERN, max(0., math.sin(t*4))*ease((t-1)/1.5))
        explorer(brush, lambda *p: (TOWER[0]+p[0], SUMMIT+1+p[1], TOWER[1]+p[2]), ((3, 0, 9), (.5, 0, 6.6)), t, 1., wave(t-5)*.7)
    elif t < 20:
        puff("trail", "motes", focus, LANTERN, .8)
    elif t < 48:
        for number in range(8):                           # the shadows go back to their shelters, the birds wake up
            angle = clock*.12+number*.8
            if t > 38:
                brush.bird(offset(focus, (22*math.sin(angle), 6+number, 22*math.cos(angle))), angle/math.tau+.25, number)
    else:
        if brush.beat(("dawn",), int(t > 50.5)):
            brush.call("rooster", .6)
        for step, (points, start) in enumerate((
                (((-13, 0, -1.5), (-5, 0, 3)), 0.), (((-13, 0, 8.5), (-3, 0, 6)), .7), (((12, 0, 7.5), (4, 0, 5)), 1.1),
                (((-3.5, 0, -11.5), (-1, 0, -4.5)), .4), (((12.5, 0, -8), (4.5, 0, -2)), 1.5))):
            explorer(brush, lambda *p: at(VILLAGE, *p), points, t-47-start, 1.5, wave(t-54.5-start*.8)*.8, step % 3)
        for number in range(26):                          # flowers open around the square
            angle, far = number*2.4, 5.5+(number*7 % 13)*.45
            grown = ease((t-49-number*.12)/1.6)
            if grown > .02:
                brush.add("daisy", at(VILLAGE, far*math.sin(angle), 0, far*math.cos(angle)), .3+.45*grown*grown)
        puff("morning", "motes", at(VILLAGE, 0, 2, 0), CLOTHING, .5)
    session.render(ui, draws+brush.draws, camera(session, eye), focus, params, 750, fov)
    caption(ui, next(text for end, text in CAPTIONS if t < end or end == FINALE))
    return FINALE
