"""Drawing of the inhabitants, in the pose of what they do."""
from array import array
from dataclasses import dataclass
import math

from . import models_people, models_waste, models_yard
from .chores import Craft, Drink, Pump, Sort, Water
from .shapes import THING, pointer
from .turns import moved, pitch, product, yaw

LANE = .55          # metres between two people on the same way
# jacket, trousers, skin, hair, its style, hat of each inhabitant, then of the visitor and of the trader
LOOKS = (("ochre", "denim", "skin2", "brown_hair", "tail", None), ("sky", "khaki", "skin1", "fair_hair", "beard", "straw"),
         ("olive", "grey", "skin3", "black_hair", "bun", "yellow"),
         ("blanket", "grey", "skin3", "black_hair", "beard", None), ("awning", "khaki", "skin1", "black_hair", "tail", "straw"),
         ("khaki", "denim", "skin2", "fair_hair", "short", None), ("burlap", "denim", "skin3", "black_hair", "bun", None),
         ("denim", "khaki", "skin2", "brown_hair", "beard", "yellow"), ("grey", "olive", "skin2", "fair_hair", "bun", "straw"),
         ("shirt", "denim", "skin2", "black_hair", "short", None), ("sky", "ochre", "skin1", "brown_hair", "beard", "straw"))
# metres: height of the hips, from the hips to the neck and to the shoulders, half width of the hips and of the shoulders, bones
HIP, NECK, SHOULDER = .92, .60, .445
HIPS, SHOULDERS = .088, .190
THIGH, UPPER_ARM, HAND = .44, .30, .33
STRIDE = 1.5        # metres of two steps
EYES = 0., .115, .10 # metres from the neck to the eyes
FAR = 45.           # metres of the eye from which a mark shows the people


@dataclass
class Pose:
    """Angles of the joints in radians, below 0 forwards for the thighs and the arms; left side first."""
    thighs: tuple = (0., 0.)
    knees: tuple = (0., 0.)
    arms: tuple = (.05, .05)
    elbows: tuple = (-.25, -.25)
    back: float = 0.
    head: float = 0.
    low: float = 0.         # metres by which the hips come down


def walking(metres, loaded):
    """Two steps every STRIDE metres; the hand of the tool swings less."""
    turn = 2 * math.pi * metres / STRIDE
    thighs, knees = [], []
    for phase in (turn, turn + math.pi):
        thighs.append(-.08 - .46 * math.sin(phase))
        knees.append(.14 + .80 * max(0., math.cos(phase)) ** 2)
    swing = math.sin(turn)
    return Pose(tuple(thighs), tuple(knees), (.38 * swing, -.20 * swing), (-.45, -.55), .06 + .14 * loaded, -.04,
                .012 + .03 * abs(swing))


def working(time):
    beat = math.sin(time * 4.5)
    return Pose((-1.02 - .05 * beat, -.42), (1.25, .95), (-.85 + .22 * beat, -.70 + .25 * beat), (-.45 - .15 * beat, -.55 - .15 * beat),
                .62 + .07 * beat, -.10, .17)


PUSHED = .98        # metres from the hips to the middle of a wheelbarrow in front
LIFTED = .10        # radians by which it leans on its wheel while it rolls
WHEEL = .19, .55    # height and place of the wheel in the model
BESIDE = .95        # metres to its side when it waits


def pushing(pose):
    """The same steps, both hands on the handles."""
    return Pose(pose.thighs, pose.knees, (-.10, -.10), (-.42, -.42), .14, -.02, pose.low)


def at_table(time):
    """Upright, the hands going from side to side over a table."""
    beat = math.sin(time * 3.)
    return Pose((-.05, .06), (.06, .04), (-.62 + .16 * beat, -.62 - .16 * beat), (-.75 + .12 * beat, -.75 - .12 * beat), .16, .22, .006)


def pumping(time):
    """Both hands on the handle of a pump, the back following them."""
    beat = math.sin(3. * time)
    return Pose((-.10, .10), (.14, .10), (-.80 + .14 * beat, -.80 + .14 * beat), (-.30, -.30), .16 + .08 * beat, .12, .012)


POURING = Pose((-.22, .16), (.20, .10), (-.35, -1.05), (-.50, -.45), .22, .16, .02)
DRINKING = Pose((-.05, .05), (.06, .05), (.05, -1.05), (-.25, -1.95), .02, -.16, .004)
SITTING = Pose((-1.45, -1.42), (1.33, 1.24), (-.45, -.50), (-.95, -.85), .20, .06, HIP - .54)
LYING = Pose((-.04, -.02), (.06, .03), (.10, .10), (-.35, -.30), 0., 0., HIP - .23)
STANDING = Pose((-.03, .03), (.04, .04), low=.004)


def pose_of(town, agent, part, time):
    if agent.state == "visit":
        return walking(agent.along, False) if agent.moving else STANDING
    if agent.route and agent.along != agent.before:
        steps = walking(agent.before + (agent.along - agent.before) * part, bool(agent.load))
        return pushing(steps) if agent.barrow else steps
    if agent.state == "work" and isinstance(agent.item, Water):
        return POURING
    if agent.state == "work" and isinstance(agent.item, Pump):
        return pumping(time)
    if agent.state == "work" and isinstance(agent.item, Drink):
        return DRINKING
    if agent.state == "work" and getattr(agent.item, "by_fire", False):
        return working(time)
    if agent.state == "work":
        return at_table(time) if isinstance(agent.item, (Sort, Craft)) else working(time)
    if agent.state == "rest":
        return LYING if town.sleeping else SITTING
    return STANDING


def stance(town, agent, at, heading, part, time):
    """The pose of somebody, the turn of the whole body, the point of the ground under it and the place of its hips."""
    pose = pose_of(town, agent, part, time)
    whole = yaw(heading)
    if agent.route:         # side by side on the way, back in line at both ends
        apart = (agent.id % 3 - 1) * LANE * min(1., agent.along / 3, (agent.route.length - agent.along) / 3)
        at = (at[0] + apart * math.cos(heading), at[1], at[2] - apart * math.sin(heading))
    hips = at[0], at[1] + HIP - pose.low, at[2]
    if pose is LYING:       # the head at the back of the tent
        hips = tuple(a + b for a, b in zip(hips, moved(whole, (0, 0, -.95))))
        whole = product(whole, pitch(-math.pi / 2))
    return pose, whole, at, hips


def eyes_of(town, agent, at, heading, part, time):
    """Where the eyes of somebody are. The steps do not shake them."""
    pose, whole, _, hips = stance(town, agent, at, heading, part, time)
    x, y, z = moved(pitch(pose.back), (0, NECK, 0))
    neck = x, y + (pose.low if pose.low < .05 else 0), z
    return tuple(a + b for a, b in zip(hips, moved(whole, tuple(a + b for a, b in zip(neck, EYES)))))


def lifted(lean):
    """Move, up and along, which keeps the wheel on the ground when the wheelbarrow leans."""
    _, y, z = moved(pitch(lean), (0, *WHEEL))
    return WHEEL[0] - y, WHEEL[1] - z


def draw_barrow(things, ui, terrain, agent, at, heading, light, what):
    """The wheelbarrow, pushed or waiting beside, with its load and the tool on it while it rolls."""
    ahead, side = (PUSHED, 0.) if agent.route else (.3, BESIDE)
    s, c = math.sin(heading), math.cos(heading)
    x, z = at[0] + ahead * s + side * c, at[2] + ahead * c - side * s
    lean = LIFTED if agent.route else 0.
    up, along = lifted(lean)
    parts = [("wheelbarrow", models_yard.wheelbarrow, (0, up, along), 1., product(yaw(heading), pitch(lean)))]
    if agent.load:
        parts += [("sack", models_waste.sack, (.02 * n, .42 + .13 * n + up, .12 - .22 * n), .74, yaw(heading + 1.3 * n)) for n in range(1 + (agent.carried > 25))]
    if agent.route and agent.tool:
        parts.append((agent.tool, getattr(models_people, agent.tool), (.2, .74 + up, .0), 1., yaw(heading)))
    y = terrain.height(x, z)
    found = []
    for name, make, (a, up, b), scale, turn in parts:
        found.append(({"mesh": things.mesh(ui, name, make), "color": THING, "params": (light, 0, 0, 0), "pick": what is not None,
                       "transforms": array("f", (x + a * c + b * s, y + up, z + b * c - a * s, scale, *turn))}, what))
    return found + [(things.shadow(ui, terrain, (x, y, z), "wheelbarrow"), None)]


def draw_person(things, ui, town, agent, at, heading, part, away, chosen, inside=False):
    """Somebody, limb by limb: [(element of scene3d, what its copies are)]. Seen from `inside`, the head is not drawn."""
    jacket, trousers, skin, hair, style, hat = LOOKS[agent.id]
    pose, whole, at, hips = stance(town, agent, at, heading, part, things.time)
    light = things.light(town.terrain, at[0], at[2])
    what = None if inside or agent.state == "visit" else ("agent", [agent.id])
    found = []

    def limb(name, make, values, joint, turn):
        found.append(({"mesh": things.mesh(ui, name, make, *values), "color": THING, "params": (light, 0, 0, 0),
                       "pick": what is not None, "transforms": array("f", (*(a + b for a, b in zip(hips, moved(whole, joint))), 1., *product(whole, turn)))},
                      what))

    def after(joint, turn, bone):
        """End of a bone which hangs from a joint."""
        return tuple(a + b for a, b in zip(joint, moved(turn, (0, -bone, 0))))

    n, back = agent.id, pitch(pose.back)
    limb(f"torso{n}", models_people.torso, (jacket, trousers, skin), (0, 0, 0), back)
    if pose is LYING:
        hat = None
    if not inside:
        limb(f"head{n}{hat}", models_people.head, (skin, hair, style, hat), moved(back, (0, NECK, 0)), pitch(pose.back + pose.head))
    for k, side in enumerate((-1, 1)):
        joint, turn = (side * HIPS, -.02, 0), pitch(pose.thighs[k])
        limb(f"thigh{n}", models_people.thigh, (trousers,), joint, turn)
        limb(f"shin{n}", models_people.shin, (trousers,), after(joint, turn, THIGH), pitch(pose.thighs[k] + pose.knees[k]))
        joint, turn = moved(back, (side * SHOULDERS, SHOULDER, 0)), pitch(pose.back * .3 + pose.arms[k])
        limb(f"arm{n}", models_people.upper_arm, (jacket,), joint, turn)
        elbow, bent = after(joint, turn, UPPER_ARM), pitch(pose.back * .3 + pose.arms[k] + pose.elbows[k])
        limb(f"forearm{n}", models_people.forearm, (jacket, skin), elbow, bent)
        if side > 0 and agent.ready and not (agent.barrow and agent.route):
            limb(agent.tool, getattr(models_people, agent.tool), (), after(elbow, bent, HAND), pitch(.55 if agent.state == "work" else .20))
        if side > 0 and isinstance(agent.item, Water):
            full, pouring = agent.item.full, agent.state == "work"
            limb(f"bucket{full}", models_people.bucket, (full,), after(elbow, bent, HAND), pitch(-1.5 if pouring else 0.))
    if agent.barrow:
        found += draw_barrow(things, ui, town.terrain, agent, at, heading, light, what)
    elif agent.load:
        limb("pack", models_people.pack, (), (0, 0, 0), back)
    if pose is not LYING:
        found.append((things.shadow(ui, town.terrain, at, "sitting" if pose is SITTING else "person"), None))
    if chosen:
        found.append((things.mark(ui, at, .8), None))
    if away > FAR:
        found.append(({"mesh": things.mesh(ui, "pointer", pointer), "at": (at[0], at[1] + 2.2, at[2]), "scale": away * .008,
                       "color": THING, "params": (1, 3 + agent.id % 3, 0, 0)}, ("agent", [agent.id])))
    return found
