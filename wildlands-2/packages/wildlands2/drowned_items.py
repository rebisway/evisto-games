"""Items of the fourth campaign: voxel models, icons and journal."""

from .item_models import ALIASES, HANDLE, MODELS, box

MODELS.update({
    "paddle": (box(0,.25,0,.16,1.3,.16,0), box(0,-.6,0,.55,.7,.12,1), box(0,.95,0,.44,.14,.16,0)),
    "hatchet": (HANDLE, box(.24,.55,0,.6,.44,.16,3), box(0,.55,0,.26,.5,.26,2)),
    "hammer": (HANDLE, box(0,.66,0,.94,.36,.36,2)),
    "canvas sail": (box(0,0,0,.1,1.8,.1,0), box(.36,.1,0,.6,1.2,.08,11), box(.2,-.55,0,.9,.1,.1,0), box(-.24,.2,0,.4,.8,.08,11)),
    "stock anchor": (box(0,.1,0,.16,1.4,.16,6), box(0,.6,0,.8,.14,.14,2), box(0,-.6,0,1.1,.2,.18,6), box(-.5,-.4,0,.18,.36,.2,6),
                     box(.5,-.4,0,.18,.36,.2,6)),
    "mask": (box(0,.1,0,1.2,.6,.3,6), box(-.3,.1,.17,.44,.4,.06,8), box(.3,.1,.17,.44,.4,.06,8), box(.72,.5,0,.14,1.,.14,9)),
    "air tank": (box(0,-.1,0,.6,1.2,.6,5), box(0,.6,0,.3,.24,.3,2), box(.2,.74,0,.5,.1,.14,6)),
    "diving suit": (box(0,.55,0,.7,.6,.6,2), box(0,.55,.3,.44,.36,.08,8), box(0,-.15,0,.9,.9,.5,5), box(-.6,-.1,0,.26,.8,.34,5),
                    box(.6,-.1,0,.26,.8,.34,5), box(0,-.8,0,.8,.4,.5,6)),
    "suit part": (box(0,0,0,.9,.6,.6,5), box(0,.36,0,.6,.16,.4,2), box(0,0,.32,.4,.3,.06,8)),
    "city key": (box(0,-.2,0,.16,1.2,.16,5), box(0,.6,0,.7,.7,.16,5), box(0,.6,0,.34,.34,.2,8), box(.22,-.6,0,.34,.16,.14,5), box(.2,-.3,0,.26,.14,.14,5)),
    "register": (box(0,0,0,1.1,1.4,.3,8), box(.06,0,.02,1.,1.28,.26,3), box(-.5,0,0,.14,1.44,.34,5), box(.1,.2,.16,.5,.4,.04,5)),
    "compass": (box(0,-.1,0,1.2,.3,1.2,5), box(0,.08,0,.96,.08,.96,3), box(0,.16,.2,.12,.08,.5,9), box(0,.16,-.2,.12,.08,.5,8)),
    "glass pane": (box(0,0,0,1.2,1.4,.1,8), box(0,.72,0,1.3,.1,.16,2), box(0,-.72,0,1.3,.1,.16,2)),
    "hull ring": tuple(box(x,y,0,w,h,.5,5) for x,y,w,h in ((0,.6,.9,.26),(0,-.6,.9,.26),(-.6,0,.26,.9),(.6,0,.26,.9),(.45,.45,.3,.3),
                                                          (-.45,.45,.3,.3),(.45,-.45,.3,.3),(-.45,-.45,.3,.3))),
    "sonar": (box(0,-.2,0,.9,.5,.9,2), box(0,.2,0,.6,.3,.6,7), box(0,.5,0,.16,.4,.16,6), box(0,.74,0,.6,.1,.6,8)),
    "glow jelly": (box(0,.2,0,.9,.6,.9,8), box(0,.55,0,.6,.2,.6,7), *(box(x,-.45,z,.12,.8,.12,8) for x in (-.26,.26) for z in (-.26,.26))),
    "rotor": (box(0,0,0,.5,.5,.4,5), box(0,.6,0,.34,.8,.12,7), box(0,-.6,0,.34,.8,.12,7), box(.6,0,0,.8,.34,.12,7), box(-.6,0,0,.8,.34,.12,7)),
    "fish": (box(0,0,0,.9,.5,.24,8), box(-.6,0,0,.3,.6,.12,7), box(.5,.06,0,.24,.3,.2,8), box(.4,.1,.13,.1,.1,.04,6), box(0,.3,0,.4,.16,.1,7)),
    "sea chart": (box(0,0,0,1.5,1.1,.08,11), box(-.3,.1,.06,.5,.4,.04,8), box(.4,-.2,.06,.3,.3,.04,7), box(-.78,0,0,.12,1.2,.16,0), box(.78,0,0,.12,1.2,.16,0)),
    "screen": (box(0,0,0,1.3,.9,.2,6), box(0,0,.12,1.1,.7,.04,8), box(0,-.6,0,.4,.3,.3,2)),
})
ALIASES.update({
    "driftwood": "wood", "round stone": "flint", "fresh water": "canteen", "scrap iron": "iron", "ship timber": "planks",
    "palm fiber": "conductor", "ship lantern": "campfire", "porthole": "mask", "rubber": "coal", "hatch lever": "strut", "pipe collar": "alloy",
    "pump part": "twelve-tooth gear", "sealing plate": "tablet", "city battery": "battery", "city cable": "conductor", "iron axle": "strut",
    "sea ore": "copper", "strong plate": "tablet", "adapter": "capsule", "memory module": "capsule", "bench": "planks",
    "regulator valve": "twelve-tooth gear", "road slab": "tablet", "material": "planks", "beach beacon": "campfire", "saw": "hatchet",
    "rudder blade": "paddle", "food": "fish", "seat": "planks"})

# One page for each mission reached, then the last one.
JOURNAL = (
    "Three hundred years ago the sea covered everything. Tonight it gave me back, on a rock, with my logbook.",
    "Smoke rises in the east: a port, or what is left of one. My raft will hold that far.",
    "The boat holds the sea. The chart marks a cargo ship, thirteen metres down.",
    "Behind the lock, a window; behind the window, a city. Its avenues are intact.",
    "The station is dry. The register speaks of a machine which holds back the ocean, and of its currents.",
    "The lighthouse turns again. Its ray points at the old shipyard.",
    "The submarine is tight. The sonar draws a rift so deep that the echo comes back late.",
    "The regulator never stopped. It has been adding water for three centuries, by mistake.",
    "Forty families live on these rafts. Nothing will move before each of them is safe.",
    "Three stations, one order. They will withdraw the water, when we say so.",
    "After three hundred years, we can walk towards the horizon at last.",
)
