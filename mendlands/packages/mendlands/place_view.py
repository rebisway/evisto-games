"""Drawing of what the player builds: the site, the building which rises, and what it holds."""
from array import array
import math

from . import models_energy, models_forest, models_garden, models_lake, models_landfill, models_machine_yard, models_market, models_pen, models_scars, models_vale, models_waste, models_water, models_works, models_yard
from .cereals import Field
from .garden import STAGES as GROWN, Garden
from .herds import BUNDLE, Pen
from .nursery import STAGES as TRAY_LOOKS, Nursery
from .places import PLANS, SORTED
from .improvements import IMPROVEMENTS, Works
from .removal import Removal
from .shapes import THING
from .turns import yaw
from .vale_view import crops as standing

STAGES = 6              # looks of a building while it rises
PIECE = 20              # kg shown by a piece in a storage area, 10 in the boxes of a sorting area
TINT = .55              # of what is pointed at, see things.py
# model, height of a layer, distance between two pieces of a layer
PILES = {"mixed_waste": (models_waste.sack, .34, .5), "scrap_wood": (models_waste.planks, .17, .3), "scrap_metal": (models_waste.sheets, .12, .3),
         "gravel": (models_yard.gravel, .22, .46), "organic_waste": (models_yard.organic, .22, .46), "compost": (models_landfill.compost, .22, .46), "scrap_glass": (models_yard.glass_crate, .28, .5),
         "scrap_plastic": (models_yard.plastic, .36, .5), "scrap_rubber": (models_yard.tyres, .5, .5), "inert_residue": (models_yard.residue, .26, .46),
         "board": (models_yard.board, .11, .34), "sand": (models_yard.sand, .22, .46), "charcoal": (models_yard.charcoal, .22, .46), "vegetables": (models_garden.vegetables, .27, .5),
         "soiled_earth": (models_market.soiled_earth, .45, .55), "grain": (models_vale.grain, .38, .5), "flour": (models_vale.flour, .42, .5), "bread": (models_vale.bread, .2, .55)}
LONG = "scrap_wood", "scrap_metal", "board"     # laid side by side, by two
BAY = 12                # pieces of one kind in a bay of a storage area
MAKERS, STAKES = ({kind: getattr(models, start + kind) for models in (models_yard, models_water, models_garden, models_market, models_lake, models_machine_yard, models_pen, models_energy, models_forest, models_works, models_landfill, models_vale, models_scars) for kind in PLANS if hasattr(models, start + kind)} for start in ("", "stakes_"))
BETTER = {kind: getattr(models, "better_" + kind) for models in (models_yard, models_water) for kind in IMPROVEMENTS if hasattr(models, "better_" + kind)}


def storage_pieces(held):
    """(kind, x, height, z, turn, scale) of what lies in a storage area: three rows of three bays, then a second level."""
    bay = 0
    for kind, (_, high, wide) in PILES.items():
        left = math.ceil(held.get(kind, 0) / PIECE)
        while left:
            column, row, above = bay % 3, bay // 3 % 3, bay // 9
            for n in range(min(left, BAY)):
                layer, side = divmod(n, 2) if kind in LONG else divmod(n, 4)
                x, z = (0, side - .5) if kind in LONG else (side % 2 - .5, side // 2 - .5)
                yield (kind, -1.28 + 1.28 * column + x * wide, models_yard.FLOOR + high * layer + 1.1 * above, -1.25 + 1.2 * row + z * wide, .35 * (n * 7 % 5 - 2) if wide > .4 else math.pi / 2 + .05 * (n * 7 % 5 - 2), .78)
            left -= min(left, BAY)
            bay += 1


def sorting_pieces(held):
    """The same in a sorting area: the mixed waste on the ground before the boxes, a kind in each box."""
    for n in range(math.ceil(held.get("mixed_waste", 0) / 10)):
        layer, column = divmod(n, 7)
        yield "mixed_waste", -2.6 + .56 * column + .2 * (layer % 2), .30 * layer, -.55 + .18 * (column % 2), n * 1.7, .85
    kinds = [kind for kind in PILES if kind in SORTED]
    for kind, (x, z) in zip(kinds, models_yard.BINS):
        for n in range(min(4, math.ceil(held.get(kind, 0) / 10))):
            yield kind, x, .08 + .6 * PILES[kind][1] * n, z, n * 1.3, .8 if kind in ("gravel", "organic_waste", "scrap_rubber", "inert_residue") else .55


def shop_pieces(held):
    """The same in a workshop: the boards on their rack, the rest along the wall."""
    for n in range(min(8, math.ceil(held.get("board", 0) / 8))):
        yield "board", 2.15 + .16 * (n % 2 * 2 - 1), .14 + .65 * (n // 6) + .11 * (n % 6 // 2), -1.05, 0., .74
    for column, kind in enumerate(kind for kind in held if kind != "board"):
        _, high, _ = PILES[kind]
        for n in range(min(8, math.ceil(held[kind] / 10))):
            yield kind, -2.2 + 1.15 * column, high * .8 * n, -1.0, math.pi / 2 + .06 * (n % 3) if kind in LONG else n * 1.3, .72


def market_pieces(held):
    """The goods between the shelves and the counter, those of a kind together."""
    for column, kind in enumerate(held):
        _, high, _ = PILES[kind]
        for n in range(min(9, math.ceil(held[kind] / PIECE))):
            yield kind, -2.4 + 1.2 * (column % 5), high * .8 * (n // 3), -1.35 + .62 * (n % 3), math.pi / 2 + .06 * (n % 3) if kind in LONG else n * 1.3, .72


def garden_pieces(held):
    """The crates of the harvest, in the alley."""
    for n in range(math.ceil(held.get("vegetables", 0) / 5)):
        yield "vegetables", 0., models_garden.ALLEY + .27 * (n // 2), 1.75 - .62 * (n % 2), .1 * (n % 3 - 1), .85


def crops(garden):
    """(model, x, height, z, turn, scale) of what grows in the beds: a row of each vegetable."""
    for bed, middle in zip(garden.beds, models_garden.BEDS):
        if not bed.sown:
            continue
        for row, z in enumerate(models_garden.ROWS):
            make = models_garden.CROPS[(row + (middle > 0)) % len(models_garden.CROPS)]
            for n in range(9):
                size = (.2 + 1.1 * bed.stage / GROWN) * (.9 + .05 * (n * 7 % 5))
                yield make, middle - 1.88 + .47 * n, models_garden.RIDGE, z, n * 2.4 + row, size


def pen_pieces(held):
    """The manure, in a corner."""
    for n in range(math.ceil(held.get("organic_waste", 0) / 10)):
        yield "organic_waste", 3.3 - .5 * (n % 2), .22 * (n // 4), 1.2 - .5 * (n // 2 % 2), 1.3 * n, .8


def fodder(pen):
    """(model, x, height, z, turn, scale) of what the animals of a pen eat and drink."""
    x, z = models_pen.RACK
    for n in range(math.ceil(pen.hay / BUNDLE)):
        yield models_pen.hay, x - .5 + .5 * n, .42, z, 1.1 * n, 1.
    if pen.water > 0:
        yield models_pen.trough_water, models_pen.TROUGH[0], models_pen.SURFACE, models_pen.TROUGH[1], 0., 1.


def trays(nursery):
    """The same of what grows in the trays."""
    for (x, z), tray in zip(models_forest.TRAYS, nursery.looks):
        if tray >= 0:
            yield models_forest.grown if tray == TRAY_LOOKS - 1 else models_forest.young, x, 0., z, 0., 1.


def kept_in(place):
    """What changes the look of a place, but for what it holds."""
    return [bed.stage for bed in place.beds] if isinstance(place, Garden) else place.stage if isinstance(place, Field) else place.looks if isinstance(place, Nursery) else [math.ceil(place.hay / BUNDLE), place.water > 0] if isinstance(place, Pen) else None


def hall_pieces(held):
    """What lies in the part of a hall which is used again: the mixed waste by the hopper, a heap of each kind along the front."""
    for n in range(min(12, math.ceil(held.get("mixed_waste", 0) / 40))):
        yield "mixed_waste", -4.4 + .5 * (n % 4), .2 + .3 * (n // 4), .9 + .3 * (n % 2), 1.7 * n, .8
    for column, kind in enumerate(kind for kind in held if kind != "mixed_waste"):
        for n in range(min(4, math.ceil(held[kind] / 25))):
            yield kind, -1.9 + .95 * column, .2 + .8 * PILES[kind][1] * n, 1.75, math.pi / 2 if kind in LONG else n * 1.3, .55


def composter_pieces(held):
    """What rots in the first two bays, and what is ready in the last one."""
    for n in range(min(8, math.ceil(held.get("organic_waste", 0) / 18))):
        yield "organic_waste", -1.35 + 1.3 * (n % 2), .12 + .22 * (n // 2), -.1, 1.3 * n, 1.
    for n in range(min(5, math.ceil(held.get("compost", 0) / 15))):
        yield "compost", 1.35, .12 + .2 * n, -.1, 1.7 * n, 1.05


def vault_pieces(held):
    """The drums and the bags it keeps, under its roof."""
    for n in range(min(18, math.ceil(held.get("soiled_earth", 0) / 60))):
        yield "soiled_earth", -1.9 + .55 * (n % 6), .25 + .45 * (n // 12), -.55 + .6 * (n // 6 % 2), 1.3 * n, .8
    for n in range(min(8, math.ceil(held.get("inert_residue", 0) / 40))):
        yield "inert_residue", 1.55 + .45 * (n % 2), .25 + .26 * (n // 4), -.55 + .55 * (n // 2 % 2), n * 1.1, .8


def field_pieces(held):
    """The sacks and the crates of the harvest, where one comes in."""
    for column, kind in enumerate(held):
        for n in range(min(8, math.ceil(held[kind] / 10))):
            yield kind, -.3 + .55 * (n % 2) + .9 * column, .16 + PILES[kind][1] * (n // 4), 4.3 - .5 * (n // 2 % 2), 1.3 * n, .85


def mill_pieces(held):
    """The sacks along the front wall."""
    for column, kind in enumerate(kind for kind in ("grain", "flour", "organic_waste") if held.get(kind)):
        for n in range(min(6, math.ceil(held[kind] / 20))):
            yield kind, -2.05 + .5 * (n % 2) + 1.05 * column, .0 + .36 * (n // 2), 2.85, 1.3 * n, .85


def bakery_pieces(held):
    """The bread on the table and under it, the flour and the wood beside."""
    for n in range(min(8, math.ceil(held.get("bread", 0) / 5))):
        yield "bread", 1.5, .87 + .19 * (n // 2) if n < 4 else .05 + .19 * (n // 2 - 2), .55 + .45 * (n % 2) - .2, .1 * (n % 3 - 1), .9
    for n in range(min(4, math.ceil(held.get("flour", 0) / 8))):
        yield "flour", .8 + .4 * (n % 2), .38 * (n // 2), 1.35, 1.7 * n, .8
    for n in range(min(4, math.ceil(held.get("scrap_wood", 0) / 5))):
        yield "scrap_wood", -1.9, .14 * n, 1.2, math.pi / 2, .5


def washer_pieces(held):
    """The earth which waits on one side, the clean gravel on the other."""
    for n in range(min(9, math.ceil(held.get("soiled_earth", 0) / 40))):
        yield "soiled_earth", -2.6 + .6 * (n % 3), .45 * (n // 6), 1.55 - .55 * (n // 3 % 2), 1.3 * n, .8
    for n in range(min(8, math.ceil(held.get("gravel", 0) / 40))):
        yield "gravel", 1.6 + .5 * (n % 3), .2 * (n // 6), 1.5 - .5 * (n // 3 % 2), 1.1 * n, .95
    for n in range(min(3, math.ceil(held.get("inert_residue", 0) / 30))):
        yield "inert_residue", .4 + .45 * n, .0, 1.6, 1.7 * n, .8


def site_pieces(held):
    """The materials brought to a site, in front of it."""
    for column, (kind, kg) in enumerate(held.items()):
        for n in range(math.ceil(kg / 10)):
            yield kind, -1. + 1.3 * column, PILES[kind][1] * n, .3, .1 * (n % 3), .8


class PlaceView:
    def __init__(self):
        self.shown, self.kept = None, []

    def forget(self):
        self.shown = None

    def draws(self, things, ui, town):
        """[(element of scene3d, what its copies are)] of all the places but the depot."""
        terrain, places = town.terrain, town.yard.places
        state = [(place.kind, place.x, place.z, place.done, dict(place.held), kept_in(place)) for place in places[1:]], town.yard.changes, terrain.version, things.brush
        if self.shown != state:
            self.shown, self.kept = state, []
            casters = []
            for number, place in enumerate(places[1:], 1):
                going = next((other for other in places if isinstance(other, Removal) and other.target is place), None)
                self.add(terrain, place, places.index(place.target) if isinstance(place, (Works, Removal)) else number, going)
                if place.built and place.kind not in ("works", "removal", "garden", "pen", "filter_bed", "gantry", "nursery", "recycler", "mechanic", "quarters", "battery", "wheel", "composter", "vault", "lookout", "field", "seed_bank", "mill", "bakery", "washer"):
                    casters.append((place.kind, place.x, place.z, 1.))
            self.kept += things.shadows(ui, terrain, casters)
        return self.kept

    def add(self, terrain, place, number, going=None):
        floor, what = place.floor(terrain), ("place", [number])
        for name, make, share in looks(place, going):
            self.kept.append((element(name, make, share, place, floor), what))
        groups = {}
        pieces = {"storage": storage_pieces, "sorting": sorting_pieces, "craft_shop": shop_pieces, "recycler": hall_pieces, "mechanic": hall_pieces, "composter": composter_pieces, "vault": vault_pieces, "field": field_pieces, "mill": mill_pieces, "bakery": bakery_pieces, "washer": washer_pieces, "market": market_pieces, "garden": garden_pieces, "pen": pen_pieces}.get(place.kind, lambda held: ()) if place.built else site_pieces
        for kind, x, y, z, turn, scale in pieces(place.held):
            groups.setdefault(PILES[kind][0], array("f")).extend((*spot(place, x, floor + y, z + (place.plan.front if isinstance(place, Works) else 0)), scale, *yaw(place.turn + turn)))
        for make, x, y, z, turn, scale in crops(place) if place.built and isinstance(place, Garden) else standing(place) if place.built and isinstance(place, Field) else fodder(place) if place.built and isinstance(place, Pen) else trays(place) if place.built and isinstance(place, Nursery) else ():
            groups.setdefault(make, array("f")).extend((*spot(place, x, floor + y, z), scale, *yaw(place.turn + turn)))
        for make, spots in groups.items():
            self.kept.append(({"model": make, "transforms": spots, "color": THING, "params": (1, 0, 0, 0)}, ("place", [number] * (len(spots) // 8))))

    @staticmethod
    def planned(terrain, place, allowed):
        """The building where the pointer is, tinted when it can stand there, else only its stakes."""
        make = (MAKERS if allowed else STAKES)[place.kind]
        return {**element(make.__name__, make, 1., place, place.floor(terrain)), "params": (1, TINT if allowed else 0, 0, 0), "pick": False}, None


def spot(place, x, y, z):
    x, z = place.at(x, z)
    return x, y, z


def looks(place, going=None):
    """(name, model, share of its parts) of what stands there, `going` being its removal. An improvement rises on its building, which is drawn by itself."""
    if isinstance(place, Removal):      # its building is lowered instead
        return []
    if isinstance(place, Works):
        kind, stage = place.target.kind, STAGES * place.done // place.plan.effort
        return [(f"better_{kind}#{stage}", BETTER[kind], stage / STAGES)] if stage else []
    if place.built and going:
        stage = STAGES - STAGES * going.done // going.plan.effort
        return [(f"{place.kind}#{stage}", MAKERS[place.kind], stage / STAGES)] if 0 < stage < STAGES else [(place.kind, MAKERS[place.kind], 1.)] if stage else []
    if place.built:
        return [(place.kind, MAKERS[place.kind], 1.)]
    stage = STAGES * place.done // place.plan.effort
    found = [(f"stakes_{place.kind}", STAKES[place.kind], 1.)]
    return found + [(f"{place.kind}#{stage}", MAKERS[place.kind], stage / STAGES)] if stage else found


def element(name, make, share, place, floor):
    return {"model": make, "name": name, "share": share, "transforms": array("f", (place.x, floor, place.z, 1., *yaw(place.turn))),
            "color": THING, "params": (1, 0, 0, 0)}
