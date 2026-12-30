"""Items of the sixth campaign: voxel models, icons and journal."""

from .item_models import ALIASES, MODELS, box

MODELS.update({
    "night fruit": (box(0,-.1,0,.8,.8,.8,10), box(0,-.1,0,.9,.5,.5,10), box(.2,.1,.41,.16,.16,.06,9), box(-.2,-.2,.41,.16,.16,.06,9),
                    box(0,.42,0,.1,.3,.1,0), box(.18,.52,0,.34,.08,.2,7)),
    "mushroom": (box(0,-.35,0,.3,.7,.3,11), box(0,.12,0,1.,.3,1.,8), box(0,.32,0,.66,.2,.66,8), box(.3,.3,.3,.16,.1,.16,9), box(-.25,.3,-.3,.16,.1,.16,9)),
    "medallion": (box(0,-.1,0,.8,.8,.14,5), box(0,-.1,.08,.5,.5,.06,9), box(0,-.1,.12,.24,.24,.06,2), box(0,.46,0,.16,.4,.08,6)),
    "star journal": (box(0,0,0,1.,1.3,.26,10), box(.06,0,0,.96,1.2,.2,11), box(0,.1,.15,.1,.5,.04,9), box(0,.1,.15,.5,.1,.04,9)),
    "low crystal": (box(0,0,0,.5,1.1,.5,8), box(0,.62,0,.3,.3,.3,8), box(.32,-.3,.1,.26,.6,.26,8)),
    "high crystal": (box(0,0,0,.4,1.3,.4,10), box(0,.72,0,.22,.3,.22,10), box(-.3,-.3,.1,.26,.8,.26,10), box(.28,-.4,-.1,.22,.5,.22,10)),
})
ALIASES.update({"glowing wood": "wood", "emergency crystal": "crystal", "portable beacon": "lamp", "plain crystal": "crystal",
                "village lantern": "lantern", "strong crystal": "high crystal", "light receiver": "lens", "glowing seed": "seeds",
                "roof panel": "plate", "lens plan": "plan", "quartz piece": "crystal", "fine pane": "glass pane",
                "safety filter": "glass pane", "clock module": "clock"})

# One page for each mission reached, then the last one.
JOURNAL = (
    "The lamps of the hut are dying. My grandmother said that light once fell from the sky. Nobody believed her.",
    "The village has let me in. They count their crystals each evening, although the word evening has lost its meaning.",
    "The six lanterns hold. Under the hill, the veins of crystal beat like something which sleeps.",
    "The great crystal lights the post. On the map, three towers looked at each other over the hills.",
    "The three lighthouses answer each other again. Their last ray points at a forest which no one enters.",
    "The shadows were only afraid. In the hiding place, someone had drawn a golden circle, over and over.",
    "The sky was a machine, and the machine has stopped. It can be woken, but it needs an eye of glass.",
    "The great lens went up into the clouds. I am going to follow it.",
    "Beyond the fortress hangs a hall of discs. All of them have been stopped on the same hour.",
    "The core is warm. It weighs nothing. The last lighthouse stands in the middle of the lake, broken in two.",
    "So that was the day.",
)
