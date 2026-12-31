"""Common ending: once the six worlds are finished, their people bring their lights to the valley, and the Heart beats again."""

import math

from .campaign import SANCTUARY
from .finale import CLOTH, cuboid, ease, mix, offset
from .sky import DAY, sky_draw
from .staging import film, walk, wave
from .surroundings import surroundings, upload
from .world import COPPER, LIT, STONE

LENGTH = 50.
COMING, GATHERING, BEATING = 7., 28., 37.    # start of each part, in seconds
PACE = 4.                                    # seconds between two travellers
HEART = (.5, 3.4, -5.5)                      # places are given from the foot of the portal
COLORS = ("#8fe07a", "#ff9a52", "#c08cff", "#52ccff", "#ffd052", "#fff4d0")
CLOTHES = (None, "#e8b48c", "#c3a6e6", "#8cc4dc", "#dcc48c", "#d8dce8")
# Where each world stands around the Heart; the player holds the light of the valley.
SPOTS = ((3.6, -8.7), (-3.2, -3.6), (4.2, -3.6), (-4.2, -6.4), (5.2, -6.4), (-2.6, -8.7))
SHOTS = (
    (COMING, ((-2.4, 6.2, -17.5), (-1.4, 5.6, -13.6)), ((.5, 5, 0), (.5, 5, 0)), 56),
    (GATHERING, ((-3.4, 4.7, -13), (-2.9, 3.9, -10.6)), ((.5, 2.2, -1), (.7, 1.6, -3)), 60),
    (BEATING, ((-9.5, 5.4, -8.6), (-7.6, 4.8, -2.6)), ((.5, 2., -5.5), (.5, 3., -5.5)), 52),
    (LENGTH, ((7, 5.5, -16), (9, 8.5, -21)), ((.5, 3.4, -5.5), (.5, 7, -3)), 56),
)
CAPTIONS = (
    (COMING, "The sixth crystal is lit: all the rings are open"),
    (COMING+PACE, "The dead planet: the wind blows again, and its people breathe it"),
    (COMING+2*PACE, "The ten realms: one world again, held by one tree"),
    (COMING+3*PACE, "The drowned lands: the streets are dry, and the sea is back in its place"),
    (COMING+4*PACE, "The mechanical world: the titan walks, and every wheel turns"),
    (GATHERING, "The last lighthouse: the sun rose, and it rises every morning"),
    (BEATING, "Six lights, one Heart"),
    (44., "The Heart of the six worlds beats again"),
    (LENGTH, "The builders have only one word left for you: welcome home"),
)
# Sounds started at given times: (time, name, volume).
CUES = (*((.8+index*.9, "crystal_high" if index % 2 else "crystal_low", .5) for index in range(6)),
        *((COMING+index*PACE, "shimmer", .5) for index in range(5)), (GATHERING, "rings", .5), (BEATING, "ignite", .8), (BEATING+.3, "complete", .6))


def complete(session):
    """Whether the six worlds are finished, the valley included."""
    return bool(session.campaign) and session.campaign.districts[SANCTUARY].quest.stage == 10 and set(range(1, 6)) <= session.awake


def due(session):
    return complete(session) and not session.reunited


def gate(session):
    district = session.campaign.districts[SANCTUARY]
    return district.position(district.quest.layout["portal"])


def cues(before, now):
    """Sounds which start between two times."""
    return [(name, volume) for at, name, volume in CUES if before < at <= now]


def pulse(clock):
    """Swelling of the Heart: two beats close together, then a rest."""
    turn = clock % 1.6
    return math.exp(-((turn-.2)/.09)**2)+.6*math.exp(-((turn-.55)/.1)**2)


def gem(vertices):
    for turn, (x, y, z) in enumerate(((.62, .62, .62), (.34, 1.02, .34), (1.02, .34, .34), (.34, .34, 1.02))):
        cuboid(vertices, (0, 0, 0), (x, y, z), LIT if turn else COPPER)


def heart(ui, meshes, base, clock, strength=1.):
    """The Heart, with the light of each world on its orbit."""
    place, beat = offset(base, HEART), pulse(clock)
    draws = [{"mesh": upload(ui, meshes, ("reunion gem",), gem), "at": place, "scale": max(.01, strength*(.95+.16*beat)),
              "turn": (clock*.04, .06*math.sin(clock*.7), 0)}, {**meshes.glow(ui, place, strength*(1.9+.7*beat)), "color": "#ffb0a0"}]
    for index, color in enumerate(COLORS):
        draws.append({**meshes.glow(ui, orbit(base, index, clock), .5*strength), "color": color})
    return draws


def orbit(base, index, clock):
    angle = math.tau*index/len(COLORS)+clock*.6
    return offset(base, (HEART[0]+1.7*math.cos(angle), HEART[1]+.35*math.sin(angle*2), HEART[2]+1.7*math.sin(angle)))


# What tells the people of each world apart, from the feet, facing -z.
GEAR = (
    (),
    (((0, 1.78, 0), (.56, .56, .54), STONE), ((0, 1.78, -.26), (.38, .26, .06), LIT), ((0, 1.2, .34), (.44, .6, .2), STONE)),
    (((0, 2.06, 0), (.5, .1, .5), COPPER), *(((x, 2.2, z), (.1, .24, .1), LIT) for x in (-.2, .2) for z in (-.2, .2))),
    (((-.13, 1.25, .36), (.2, .66, .2), COPPER), ((.13, 1.25, .36), (.2, .66, .2), COPPER), ((0, 1.79, -.22), (.42, .18, .1), LIT)),
    (((0, 2.1, 0), (.36, .3, .36), CLOTH), ((0, 1.98, 0), (.62, .07, .62), CLOTH), ((0, 2.02, -.2), (.3, .14, .1), COPPER)),
    (((0, 2.05, .02), (.5, .16, .5), CLOTH), ((0, 1.32, 0), (.72, .16, .48), CLOTH), ((0, .75, .24), (.66, .9, .06), CLOTH)),
)


def gear(ui, meshes, index, base, yaw):
    def build(vertices):
        for part in GEAR[index]:
            cuboid(vertices, *part)

    return [{"mesh": upload(ui, meshes, ("reunion gear", index), build), "at": base, "turn": (yaw/math.tau, 0, 0)}] if GEAR[index] else []


def person(ui, meshes, base, index, t):
    """Somebody who walks to their place and turns to the Heart. Return their draws and the place of their light."""
    x, z = SPOTS[index]
    goal = offset(base, (x, 0, z))
    if index:
        start = t-COMING-(index-1)*PACE
        path = (offset(base, (.5, 0, .4)), offset(base, (.5 if abs(x-.5) > 3.5 else x, 0, -2.4)), goal)
    else:                                    # the player waits in front of the ring
        start, path = t, (offset(base, (4.2, 0, -10.2)), goal)
    if start < 0:
        return [], None
    spot, yaw, gait, step = walk(path, start, 1.9)
    if spot == goal:
        yaw = math.atan2(HEART[0]-x, HEART[2]-z)+math.pi
    hail = wave(t-LENGTH+7-index*.3) if t > LENGTH-7 else 0.
    pieces = meshes.person(ui, spot, gait, max(hail, .2*(t < GATHERING+index*.5)), 0, yaw, step)
    if CLOTHES[index]:
        for piece in pieces:
            piece["color"] = CLOTHES[index]
    # The light is held in front of the right shoulder.
    ahead, side = .62, .4
    light = offset(spot, (side*math.cos(yaw)-ahead*math.sin(yaw), 1.45, -side*math.sin(yaw)-ahead*math.cos(yaw)))
    return pieces+gear(ui, meshes, index, spot, yaw), light


def scene(ui, session, base, t, clouds):
    """People, lights and Heart at a time of the scene."""
    meshes, draws = session.finale_meshes, []
    grown = ease((t-BEATING+2.5)/2.5)
    for index, color in enumerate(COLORS):
        # One light for each world, around the ring.
        angle = math.tau*index/len(COLORS)
        lit = ease((t-.8-index*.9)/.5)
        spot = offset(base, (.5+6.6*math.sin(angle), 5.5+6.6*math.cos(angle), -.6))
        if lit:
            draws.append({**meshes.glow(ui, spot, 1.15*lit*(1+.08*math.sin(t*2+index))), "color": color})
            clouds(f"crystal {index}", "sparks", spot, LIT, lit*(1-ease((t-1.8-index*.9)/.7)))
        pieces, light = person(ui, meshes, base, index, t)
        draws.extend(pieces)
        if not light:
            continue
        flown = ease((t-GATHERING-index*.5)/4.5)
        if flown < 1:
            x, y, z = mix(light, orbit(base, index, t), flown)
            draws.append({**meshes.glow(ui, (x, y+1.6*math.sin(math.pi*flown), z), .62), "color": color})
        else:
            draws.append({**meshes.glow(ui, orbit(base, index, t), .62), "color": color})
        if index:
            clouds("arrival", "motes", offset(base, (.5, 2., -.6)), LIT, ease((t-COMING)/1)*(1-ease((t-GATHERING)/2)))
    if grown:
        draws.extend(heart(ui, meshes, base, t, grown)[:2])
    clouds("heart", "motes", offset(base, HEART), LIT, grown)
    clouds("wake", "blast", offset(base, (.5, .2, -5.5)), STONE, .3*ease((t-BEATING)/.3)*(1-ease((t-BEATING-1)/1.5)))
    beam = ease((t-BEATING)/1.5)
    if beam:
        high = 30*beam
        pillar = upload(ui, meshes, ("reunion beam",), lambda vertices: cuboid(vertices, (0, .5, 0), (1, 1, 1), LIT))
        # Six rays leave the Heart towards the six worlds.
        for index, color in enumerate(COLORS):
            angle = math.tau*index/len(COLORS)+.05*t
            for step in range(18):
                away = step/18*high
                spot = offset(base, (HEART[0]+away*.55*math.cos(angle), HEART[1]+1+away*.8, HEART[2]+away*.55*math.sin(angle)))
                draws.append({**meshes.glow(ui, spot, .55+.35*pulse(t-step*.05)), "color": color})
        draws.append({"mesh": pillar, "at": offset(base, (HEART[0], HEART[1]+.6, HEART[2])), "scale": .16+.05*pulse(t)})
    return draws


def play(ui, session, t):
    """Draw the scene at a time."""
    base, meshes = gate(session), session.finale_meshes
    shots = [(end, [offset(base, eye) for eye in eyes], [offset(base, focus) for focus in focuses], angle)
             for end, eyes, focuses, angle in SHOTS]
    eye, focus, angle = film(shots, t)
    draws = session.mesh.sync_campaign(ui, session.campaign, base, phase=60.)
    params = (*base, DAY)

    def clouds(name, kind, place, material, strength):
        draws.extend(session.stage.cloud(ui, meshes, "reunion "+name, kind, place, material, params, strength))

    draws.extend(scene(ui, session, base, t, clouds))
    draws.extend(session.flags.draws(ui, session, base))
    draws.append(sky_draw(ui, meshes, eye, radius=108.))
    draws.extend(surroundings(ui, meshes, session.campaign, base))
    from .hotbar import TOOL_SHADER          # which needs the models

    ui.scene3d(draws, eye=eye, target=focus, fov=angle, near=.08, far=115, height=755, background="#77798f", shader=TOOL_SHADER)
    ui.begin_canvas((0, 1600), (0, 100), height=.084, equal=False, background="#101a22")
    ui.label(next((text for end, text in CAPTIONS if t < end), CAPTIONS[-1][1]), (30, 56), "#f3d9a1", 1.14, "right")
    ui.label("E  Skip", (1380, 36), "#b7c9cb", .87, "right")
    ui.end_canvas()
