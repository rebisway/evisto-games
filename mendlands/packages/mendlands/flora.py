"""The plants and the animals of each land. The rules know five roles of plants and seven of animals, named after those of the quarry; a land
gives each of them a species of its own climate, with its model, its picture and its name ("oak@vale" in the texts)."""
from .land import here

ROLES = "oak", "birch", "pine", "spruce", "bush"
# the climate of each land, then the species which holds each role there; a role which is not told keeps its own name
CLIMATES = {"temperate": {},
            "mountain": {"oak": "beech", "pine": "larch", "bush": "juniper"},
            "riverside": {"oak": "willow", "pine": "robinia", "spruce": "poplar", "bush": "elder"},
            "savanna": {"oak": "baobab", "birch": "fever_tree", "pine": "acacia", "spruce": "palm", "bush": "thorn"},
            "steppe": {"oak": "lime", "birch": "apple", "pine": "aspen", "spruce": "hornbeam", "bush": "wild_rose"},
            "mediterranean": {"oak": "olive", "birch": "almond", "pine": "umbrella_pine", "spruce": "cypress", "bush": "cistus"}}
# what grows in the meadow instead of the usual clumps
MEADOWS = {"mountain": {"pink": "heather", "yellow": "arnica"}, "riverside": {"pink": "loosestrife"}, "savanna": {"grass": "tall_grass", "purple": "flame_lily", "pink": "aloe"},
           "steppe": {"grass": "feather_grass", "purple": "cornflowers", "pink": "poppies"},
           "mediterranean": {"grass": "dry_grass", "purple": "lavender", "pink": "poppies"}}
# colour of the living ground between the clumps, against the usual one
GROUND = {"temperate": (1., 1., 1.), "mountain": (.94, 1., .96), "riverside": (1., 1.04, .96), "savanna": (1.58, 1.13, 1.10), "mediterranean": (1.30, 1.12, .96), "steppe": (1.14, 1.06, .92)}
FAUNA = {"mountain": {"birds": "jay", "deer": "stag", "foxes": "lynx", "rabbits": "hare"}, "riverside": {"birds": "kingfisher", "rabbits": "coypu"},
         "savanna": {"birds": "weaver", "rabbits": "warthog", "deer": "gazelle", "foxes": "jackal", "fish": "tilapia"}, "steppe": {"birds": "stork", "deer": "horse", "rabbits": "marmot", "foxes": "wolf", "fish": "carp"}, "mediterranean": {"birds": "hoopoe", "deer": "goat", "foxes": "genet", "fish": "carp"}}


def species(role):
    """The plant which holds a role on this land."""
    return CLIMATES[here.CLIMATE].get(role, role)


def cover(name):
    """The clump of the meadow which stands for the usual one."""
    return MEADOWS.get(here.CLIMATE, {}).get(name, name)


def animal(role):
    """The animal which holds a role."""
    return FAUNA.get(here.CLIMATE, {}).get(role, role)


def pictured(name):
    """The picture of a plant or of an animal, for its button; any other name stays as it is."""
    return species(name) if name in ROLES else animal(name)
