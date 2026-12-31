"""Rings of the builders: they link the six worlds, and their stories.

One Heart beat for the six worlds. It broke in one night: the rings went out, and each world fell in its own way.
A finished world lights its rings again: one leads back, the other one leads further on.
"""

import math

from .campaign import SAVE_KEY, SANCTUARY
from .finale import ease, mix
from .i18n import tr
from .progress import progress
from .staging import walk, wave
from .voxels import BRONZE, DARK, FLUID
from .world import LIT, STONE

EPILOGUE = 11.               # seconds after a finale, in front of the ring which wakes up
REACH = 3.4
HIGH = 3.6                   # middle of a ring, above its ground
# Worlds in the order of the rings: scenario and title.
WORLDS = (("awakening", "The Builders' Legacy"), ("orma", "The Dead Planet"), ("realms", "The Ten Elemental Realms"),
          ("drowned", "The Drowned Lands"), ("mechanical", "The Mechanical World"), ("lighthouse", "The Last Lighthouse"))
# Feet of the two rings of each world: the one where the player arrives, the one which leads on.
RINGS = {
    "wildlands2_orma_world": ((102, 61, 146), (377, 61, 330)),
    "wildlands2_realms_world": ((129, 61, 194), (288, 61, 314)),
    "wildlands2_drowned_world": ((78, 61, 120), (252, 43, 291)),
    "wildlands2_mechanical_world": ((127, 61, 142), (343, 31, 355)),
    "wildlands2_lighthouse_world": ((127, 61, 108), (356, 61, 367)),
}
# Points which the rings face.
FACING = {
    "wildlands2_orma_world": ((112, 150), (382, 336)),
    "wildlands2_realms_world": ((138, 190), (288, 288)),
    "wildlands2_drowned_world": ((74, 128), (252, 309)),
    "wildlands2_mechanical_world": ((132, 156), (352, 348)),
    "wildlands2_lighthouse_world": ((111, 116), (352, 357)),
}
INDEX = {key: index for index, key in enumerate((SAVE_KEY, *RINGS))}
# Engraving of the ring of arrival, by world.
ENGRAVINGS = {
    1: "Engraved on the ring: We came here to live under another sun. Then the Heart broke, and the air grew thin. We left a voice to call you.",
    2: "Engraved on the ring: One Heart beat for six worlds. It was kept here. It broke in a single night.",
    3: "Engraved on the ring: The night the Heart broke, the sea began to rise. Our engineers chose to stay.",
    4: "Engraved on the ring: The night the Heart broke, all the wheels stopped together. Whoever comes, wind up the first one.",
    5: "Engraved on the ring: The night the Heart broke, the sky stopped turning. Light one lamp, then another. We will see them.",
}
# Captions after each finale, about the next world.
EPILOGUES = {
    1: ("The voice in the desert was calling the ring", "On the other side, a world is coming apart: its Heart is broken"),
    2: ("The Heart beats again, and the rings hear it", "On the other side, one can hear the sea, where there was a country"),
    3: ("The sea gives back a ring of the builders", "On the other side: hills of rust, and wheels as large as houses"),
    4: ("The titan used to walk from ring to ring", "On the other side, it is night. It has been night for centuries"),
    5: ("The first ray goes through the ring, and through all the others", "Six worlds, one Heart. In the valley, the builders are waiting for you"),
}


def awake(ui, plots, maps):
    """Indices of the finished worlds."""
    return {index for index, (scenario, _) in enumerate(WORLDS) if (progress(ui, scenario, plots, maps)[1] or 0) >= 1}


def toward(session, onward):
    """Angle of the front of a ring."""
    x, _, z = RINGS[session.save_key][onward]
    a, c = FACING[session.save_key][onward]
    return math.atan2(a-x, c-z)


def near(session):
    """Ring in reach: 0 for the arrival, 1 for the one which leads on, or None."""
    for onward, (x, y, z) in enumerate(RINGS.get(session.save_key, ())):
        if math.hypot(session.position[0]-x-.5, session.position[2]-z-.5) < REACH and abs(session.position[1]-y) < 3:
            return onward
    return None


def leads(session, onward):
    """Index of the world behind a ring."""
    return (INDEX[session.save_key]+(1 if onward else -1)) % len(WORLDS)


def hint(session):
    onward = near(session)
    if onward is None or session.world.driving:
        return None
    if session.world.over:
        return tr("Press E / Y to cross the ring: {0}", WORLDS[leads(session, onward)][1])
    return "Press E / Y to read the ring"


def use(session):
    """Read a ring, or cross it once this world is finished."""
    onward = near(session)
    if onward is None:
        return False
    if session.world.over:
        session.leaving = leads(session, onward), onward
    else:
        session.world.message = ("The ring is dark. One of its six crystals waits for this world." if onward
                                 else ENGRAVINGS[INDEX[session.save_key]])
    return True


def arrive(session, onward):
    """Set the player in front of the ring which answers the one just crossed, when it is awake."""
    if session.save_key == SAVE_KEY:
        district = session.campaign.districts[SANCTUARY]
        if district.quest.stage == 10:
            x, y, z = district.position(district.quest.layout["portal"])
            session.position, session.world = [x+.5, float(y), z-2.5], district.quest
            session.yaw, session.controls.pitch = math.pi, -.02
    elif session.save_key in RINGS and session.world.over:
        x, y, z = RINGS[session.save_key][not onward]
        yaw = toward(session, not onward)
        session.position = [x+.5+2.4*math.sin(yaw), float(y), z+.5+2.4*math.cos(yaw)]
        session.yaw, session.controls.pitch = yaw, -.02


def portal(session):
    """Whether the player of the valley stands at the open portal."""
    x, _, z = session.campaign.districts[SANCTUARY].position(session.world.layout["portal"])
    return math.hypot(session.position[0]-x-.5, session.position[2]-z-.5) < REACH


def spots(session):
    """Rings for the map, as (x, z, whether it is open, index of the world behind it)."""
    if session.save_key == SAVE_KEY:
        district = session.campaign.districts[SANCTUARY]
        if district.quest.stage < 10:
            return []
        x, _, z = district.position(district.quest.layout["portal"])
        return [(x+.5, z+.5, True, 1)]
    return [(x+.5, z+.5, session.world.over, leads(session, onward))
            for onward, (x, _, z) in enumerate(RINGS.get(session.save_key, ()))]


# Drawing.
def frame():
    """Ring of blocks on its steps, facing +z."""
    for step in range(3):
        yield (0, .09+.18*step, 0), (7.4-1.5*step, .18, 3.-.6*step), STONE
    for a in range(-7, 8):
        for b in range(-7, 8):
            far = math.hypot(a, b)
            if 5.2 < far < 7.4:
                yield (a*.5, HIGH+b*.5, 0), (.5, .5, .8 if far > 6.2 else .56), STONE if (a+b) % 4 else BRONZE


def veil():
    for a in range(-5, 6):
        for b in range(-5, 6):
            if math.hypot(a, b) <= 5.2:
                yield (a*.5, HIGH+b*.5, 0), (.5, .5, .06), FLUID


def show(brush, place, yaw, lit, opened):
    """A ring, its lit crystals, and its veil from 0 to 1."""
    x, y, z = place
    at, turn = (x+.5, y, z+.5), yaw/math.tau
    brush.shapes(("passage",), frame, at, 1., turn)
    for index in range(len(WORLDS)):
        angle = math.tau*index/len(WORLDS)
        side, ahead = 3.1*math.sin(angle), .48
        crystal = LIT if index in lit else DARK
        brush.shapes(("passage crystal", crystal), lambda: (((0, 0, 0), (.42, .62, .34), crystal), ((0, 0, .1), (.24, .84, .24), crystal)),
                     (at[0]+side*math.cos(yaw)+ahead*math.sin(yaw), y+HIGH+3.1*math.cos(angle), at[2]-side*math.sin(yaw)+ahead*math.cos(yaw)),
                     1.+.08*(index in lit)*math.sin(brush.clock*2+index), turn)
    if opened > 0:
        count = len(brush.draws)
        brush.shapes(("passage veil",), veil, at, 1., turn)
        for draw in brush.draws[count:]:
            draw.update(blend=True, color=f"#ffffff{round(150*opened):02x}")
        brush.loop("glow", (x+.5, y+2., z+.5), .35*opened, 14)


def draw(session, brush):
    """The two rings of the world, except the one which the epilogue shows."""
    over = session.world.over
    for onward, place in enumerate(RINGS.get(session.save_key, ())):
        if onward and session.scene and over:
            continue
        lit = session.awake | {INDEX[session.save_key]} if over else session.awake-{INDEX[session.save_key]}
        show(brush, place, toward(session, onward), lit, float(over))
        # A finished world shows the way to the next one from afar.
        x, y, z = place
        if over and onward and session.scene is None and math.dist(session.position, place) > 14:
            brush.shapes(("passage light",), lambda: (((0, 0, 0), (.16, 24, .16), LIT),), (x+.5, y+HIGH*2+12, z+.5))


def epilogue(ui, session, t):
    """After a finale: the crystal of this world lights up, the ring opens, the player walks to it."""
    own = INDEX[session.save_key]
    x, y, z = place = RINGS[session.save_key][1]
    yaw = toward(session, 1)

    def at(side, up, ahead):
        return (x+.5+side*math.cos(yaw)+ahead*math.sin(yaw), y+up, z+.5-side*math.sin(yaw)+ahead*math.cos(yaw))

    share, hand = ease(t/EPILOGUE), -1 if own == 5 else 1       # a flag stands on the other side in the last world
    eye, focus = mix(at(6.4*hand, 2.6, 9.6), at(3.4*hand, 2.2, 7.6), share), at(0, 3.2, 0)
    position = session.position
    session.climate = session.campaign.climate = session.plot.climate(session.world)
    session.position = list(focus)
    try:
        params = session.light(eye)
        brush = session.brush(ui, params, focus)
        draws = session.landscape(ui, focus, params, brush, 8.)
        if brush.beat(("passage", own), int(t > 2.)):
            brush.call("ignite", .8)
        opened = ease((t-3)/2.5)
        show(brush, place, yaw, session.awake | {own} if t > 2 else session.awake-{own}, opened)
        for name, kind, spot, strength in (
                ("crystals", "sparks", at(3.1*math.sin(math.tau*own/6), HIGH+3.1*math.cos(math.tau*own/6), .6), ease((t-2)/.2)*(1-ease((t-3)/.6))),
                ("veil", "motes", at(0, 2., .6), opened)):
            draws.extend(session.stage.cloud(ui, session.finale_meshes, "passage "+name, kind, spot, LIT, params, strength))
        # The player comes from the side and stops on the steps.
        path = at(-5.4*hand, 0, 6.5), at(-.4*hand, 0, 2.6)
        spot, way, gait, step = walk(path, t-3.5, 1.5)
        brush.person(spot, gait, way, raised=wave(t-8.6)*.6, step=step)
        draws.extend(session.flags.draws(ui, session, focus))
        session.render(ui, draws+brush.draws, eye, focus, params, 750, 58, 300.)
    finally:
        session.position = position
    from .orma_scenes import caption     # which needs the session

    caption(ui, EPILOGUES[own][t > EPILOGUE*.5])
