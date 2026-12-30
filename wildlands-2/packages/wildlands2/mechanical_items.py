"""Items of the fifth campaign: voxel models, icons and journal."""

from .item_models import ALIASES, HANDLE, MODELS, box

MODELS.update({
    "wrench": (box(0,-.2,0,.2,1.2,.16,2), box(-.2,.6,0,.22,.5,.18,2), box(.2,.6,0,.22,.5,.18,2), box(0,.42,0,.5,.22,.18,2), box(0,-.7,0,.3,.24,.2,5)),
    "coil": (box(0,0,0,.6,.9,.6,5), box(0,.5,0,.9,.14,.9,6), box(0,-.5,0,.9,.14,.9,6), box(0,.2,0,.68,.1,.68,9), box(0,-.2,0,.68,.1,.68,9)),
    "blade": (box(0,0,0,1.3,.5,.12,0), box(0,0,.08,1.1,.1,.06,5), box(-.7,0,0,.16,.6,.2,2)),
    "piston part": (box(0,.4,0,.8,.6,.8,2), box(0,.4,0,.88,.14,.88,5), box(0,-.35,0,.24,1.,.24,3), box(0,-.8,0,.44,.24,.4,5)),
    "plan": (box(0,0,0,1.5,1.1,.08,8), box(0,.2,.06,.9,.08,.04,11), box(-.3,-.1,.06,.3,.3,.04,11), box(.3,-.1,.06,.3,.3,.04,11),
             box(-.78,0,0,.12,1.2,.16,0), box(.78,0,0,.12,1.2,.16,0)),
    "colossal part": (box(0,0,0,1.4,.8,.9,2), box(0,.5,0,1.,.24,.7,5), box(0,0,.48,.7,.4,.06,9)),
    "boiler plate": (box(0,0,0,1.2,1.,.16,5), *(box(x,y,.1,.14,.14,.08,2) for x in (-.45,.45) for y in (-.35,.35))),
    "work hammer": (HANDLE, box(0,.66,0,.94,.36,.36,6), box(0,.66,0,.3,.4,.4,5)),
    "lens": (box(0,0,0,.9,.9,.2,8), box(0,.55,0,1.1,.16,.3,5), box(0,-.55,0,1.1,.16,.3,5), box(.55,0,0,.16,1.1,.3,5), box(-.55,0,0,.16,1.1,.3,5)),
})
ALIASES.update({"old timber": "wood", "square stone": "flint", "scrap metal": "iron", "steam coal": "coal", "copper ore": "copper",
                "dynamo part": "coil", "pump piston": "piston part", "relay": "capsule", "clockwork spring": "coil", "navigation part": "lens",
                "crane part": "strut", "output lamp": "campfire"})

# One page for each mission reached, then the last one.
JOURNAL = (
    "I woke up on a plate of metal covered with moss. Nothing turns here any more. Everything was made to turn.",
    "The door of the workshop is open. Behind the hill, water sleeps in front of a mill.",
    "The saw sings again. In the east, a locomotive waits for its fire.",
    "The whistle carried far: lamps answered it, one second, then went out.",
    "The town has light. The school has rules engraved on its walls: both, either, not.",
    "The machines know how to choose now. The great hall can work without me.",
    "The first container is full. The rails go round the whole country, as if they enclosed something.",
    "From the cable car I saw the land tilt. The clouds do not move: we do.",
    "The automatons bring parts too large for any machine of this country.",
    "The plan has shoulders, hips, a neck. I am not standing on a mountain.",
    "Navigation system operational. Destination unknown. I have never slept so well.",
)
