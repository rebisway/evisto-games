"""The boxes of the level drawn with their materials."""
from ..render.geometry import ASHLAR, BRICK, COBBLES, IRON, PAVING, PLANKS, SLATE
from ..sim.level import BOXES
from .palette import DARK, BLUE, RED_BRICK, PALE_STONE, WOOD


# Boxes of the level drawn as they are, with the material and colour of each family of identifiers
SKIN = {
    "ground": (COBBLES, "#716A66"), "joint": None,
    "bound": (BRICK, "#86503F"), "platform": (PAVING, "#A89C88"),
    "station": (BRICK, RED_BRICK), "station_roof": (SLATE, "#4A505A"),
    "station_floor": (PLANKS, "#6B4A2E"), "desk": None, "station_window": None, "station_sign": None,
    "canopy": None, "factory_front_near": (BRICK, RED_BRICK), "factory_front_far": (BRICK, RED_BRICK),
    "factory_lintel": None, "factory_side": (BRICK, "#8A4A37"), "factory_roof": (SLATE, "#3F444C"),
    "factory_door": None, "boiler": None, "workbench": (PLANKS, WOOD), "crate": (PLANKS, "#A37B4C"),
    "chimney": (BRICK, "#9A5238"), "stair": (ASHLAR, PALE_STONE), "stair_left": (IRON, DARK),
    "stair_right": (IRON, DARK), "landing": (PAVING, "#9E9280"), "pillar": (IRON, BLUE),
    "rail": (IRON, DARK), "high_shed": (BRICK, RED_BRICK), "high_shed_roof": (SLATE, "#454B55"),
    "lantern_post": None, "lantern": None,     # a street lamp stands there (town.py)
    "pit": (IRON, "#8F7334"),
    "call_post": (IRON, DARK), "lift_guide": (IRON, BLUE), "lift_beam": (IRON, BLUE),
    "locomotive": None, "lock_post": None,
}


def skin(identifier):
    """The longest family the identifier begins with."""
    return SKIN[max((name for name in SKIN if identifier.startswith(name)), key=len)]


def shell(b):
    for box in BOXES:
        look = skin(box.id)
        if look:
            b.box(box.low, box.high, *look)
