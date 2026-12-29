"""Items of the third campaign: voxel models, icons and journal."""

from .item_models import ALIASES, GEAR, HANDLE, MODELS, SHARD, box

ESSENCES = ("earth", "water", "fire", "air", "light", "shadow", "metal", "life", "time")


def orb(tint, core):
    return (box(0,0,0,.9,.9,.9,tint), box(0,.52,0,.6,.16,.6,core), box(0,-.52,0,.6,.16,.6,core),
            box(.52,0,0,.16,.6,.6,core), box(-.52,0,0,.16,.6,.6,core), box(0,0,.52,.6,.6,.16,core))


MODELS.update({
    "stone pickaxe": (HANDLE, box(0,.62,0,1.4,.28,.3,2), box(-.62,.46,0,.3,.26,.26,3), box(.62,.46,0,.3,.26,.26,3)),
    "maul": (HANDLE, box(0,.62,0,.9,.56,.5,2), box(0,.62,0,.3,.62,.56,5)),
    "lantern": (box(0,.1,0,.6,.7,.6,5), box(0,-.36,0,.8,.2,.8,6), box(0,.54,0,.8,.2,.8,6), box(0,.82,0,.14,.4,.14,2)),
    "veiled lantern": (box(0,.1,0,.6,.7,.6,10), box(0,-.36,0,.8,.2,.8,6), box(0,.54,0,.8,.2,.8,6), box(0,.82,0,.14,.4,.14,2)),
    "brush": (box(0,-.3,0,.2,1.1,.2,0), box(0,.36,0,.5,.24,.24,2), box(0,.66,0,.46,.42,.2,11)),
    "fossil": (box(0,-.1,0,1.3,.4,1.,11), box(0,.14,.1,.7,.12,.12,3), box(.25,.14,.3,.12,.12,.4,3), box(-.2,.14,-.1,.12,.12,.4,3)),
    "plume": (box(0,0,0,.12,1.7,.1,1), box(.12,.25,0,.34,.9,.08,3), box(-.12,.1,0,.34,.9,.08,3)),
    "wing": (box(-.4,.1,0,.8,1.1,.1,3), box(.4,-.1,0,.8,.7,.1,3), box(0,-.1,.06,.12,1.6,.12,0)),
    "prism": (box(0,-.4,0,1.1,.3,.8,8), box(0,-.05,0,.8,.4,.7,3), box(0,.3,0,.4,.3,.6,8)),
    "mirror": (box(0,.1,0,1.,1.2,.1,8), box(0,.1,-.08,1.2,1.4,.1,5), box(0,-.8,0,.2,.4,.2,0)),
    "ink": (box(0,-.2,0,.7,.7,.7,6), box(0,.3,0,.4,.3,.4,10), box(0,.5,0,.5,.14,.5,2)),
    "night flower": (box(0,-.4,0,.12,.9,.12,7), box(0,.2,0,.9,.2,.3,10), box(0,.2,0,.3,.2,.9,10), box(0,.36,0,.3,.24,.3,5)),
    "sceptre": (box(0,-.2,0,.16,1.6,.16,4), box(0,.66,0,.5,.3,.3,5), box(0,.92,0,.3,.4,.24,9)),
    "horseshoe": (box(-.4,0,0,.3,1.,.4,9), box(.4,0,0,.3,1.,.4,8), box(0,-.5,0,1.1,.3,.4,2)),
    "breastplate": (box(0,.1,0,1.1,.9,.5,2), box(0,-.5,0,.8,.4,.44,2), box(0,.15,.27,.4,.4,.06,8), box(-.6,.45,0,.3,.3,.5,5),
                    box(.6,.45,0,.3,.3,.5,5)),
    "remedy": (box(0,-.2,0,.8,.7,.6,7), box(0,.3,0,.34,.4,.34,3), box(0,.54,0,.42,.16,.42,1)),
    "clock": (box(0,0,0,1.2,1.2,.3,4), box(0,0,.17,.9,.9,.06,11), box(0,.18,.22,.08,.4,.04,6), box(.14,0,.22,.32,.08,.04,6)),
    "heart": (box(-.3,.25,0,.6,.6,.5,9), box(.3,.25,0,.6,.6,.5,9), box(0,-.1,0,.9,.5,.5,5), box(0,-.45,0,.5,.4,.4,9)),
    **{f"{name} essence": orb(*tints) for name, tints in zip(ESSENCES, (
        (5,1), (8,7), (9,5), (3,8), (11,5), (10,6), (2,3), (7,11), (8,10)))},
})
ALIASES.update({
    "stone": "flint", "earth crystal": "crystal", "slab": "tablet", "clay jar": "canteen", "sand filter": "clay",
    "charcoal bed": "charcoal", "breathing tube": "strut", "spring stone": "crystal", "refractory plate": "plate",
    "heat suit": "suit", "obsidian": "coal", "red ore": "copper", "glowing alloy": "alloy", "wooden frame": "wood",
    "blade": "wing", "rudder": "plume", "glider": "wing", "metal sheet": "mirror", "light shard": "crystal",
    "light crystal": "crystal", "dark glass": "crystal", "light token": "forge seal", "shadow token": "forge seal",
    "ore": "copper", "purified ingot": "alloy", "guardian alloy": "alloy", "core": "battery", "magnet": "horseshoe",
    "joint": "motor", "white flower": "seeds", "blue flower": "seeds", "gear": "twelve-tooth gear", "axle": "strut",
    "heart shard": "crystal", "crucible": "kiln repaired", "firebrick": "clay"})

# One page for each mission reached, then the last one.
JOURNAL = (
    "The world was one. The Heart broke, and ten realms drifted apart. My ring has nine empty settings.",
    "The stones answered. They hold the bridges now, and the road leads to a dry marsh.",
    "The river runs again. It cools the slopes of the mountain of fire.",
    "The lava has gone to sleep. The warm air rises towards the hanging citadel.",
    "The wind carries me. It smells of glass and amber: the citadel of light is close.",
    "Every light throws a shadow. The forest beyond the bridge has waited for this one.",
    "Shadow does not hide: it shelters. The guardians of metal need the same care.",
    "The guardian stands. In the south-west, a forest turned to stone still holds seeds.",
    "Life came back at its own pace. The fortress of the cycles measures it.",
    "Past, present, future: the Heart needs all three. The nine essences are in my ring.",
    "What was divided is one again.",
)
