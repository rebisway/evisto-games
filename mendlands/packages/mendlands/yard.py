"""The places of the camp and the work they ask for."""
import math

from .agents import CARRY
from .basins import REACH
from .cereals import Field
from .chores import LOT, STINT, Build, Craft, Dig, Harvest, Haul, Sort, Sow, Till
from .land import here
from .places import Place, first_depot
from .garden import YIELD, Garden
from .pond import in_hollow
from .rainwater import RainSheet, Tower
from .washer import Washer
from .waste_places import KEPT, VAULTED
from .mill import Bakery, Mill
from .workshop import LONGEST, RECIPES, Workshop

STEEP = .22             # steepest ground to build on
EDGE = 8.               # metres kept from the border of the map
CROWDED = 100           # kg of room under which a sorting area or a workshop is emptied before anything else
DIGGING = 3.2           # metres from the middle of a basin to somebody who digs it
FILTERING = "sand", "charcoal", "filter"        # what a water filter takes, and itself
NEIGHBOUR = 7.          # metres around a new place where it may close the way to another one
PASSAGE = 1.6           # metres kept free around a place where people stand


class Yard:
    def __init__(self, terrain, paths, held):
        self.terrain, self.paths = terrain, paths
        self.places = [first_depot(held)]
        self.changes = 0        # grows when a place appears or goes

    @property
    def depot(self):
        return self.places[0]

    @property
    def sites(self):
        return [place for place in self.places if not place.built]

    @property
    def stores(self):
        """Where anything can be left, the depot last."""
        return [place for place in self.places if place.built and place.kind == "storage"] + [self.depot]

    @property
    def workshops(self):
        return [place for place in self.places if place.built and isinstance(place, Workshop) and not isinstance(place, Bakery)]

    @property
    def tanks(self):
        """The drums of the water towers."""
        return [place.tank for place in self.places if place.built and isinstance(place, Tower)]

    @property
    def sheets(self):
        return [place for place in self.places if place.built and isinstance(place, RainSheet)]

    @property
    def gardens(self):
        return [place for place in self.places if place.built and isinstance(place, Garden)]

    @property
    def sites_of_gardens(self):
        return [site for site in self.sites if isinstance(site, (Garden, Field))]

    @property
    def beds(self):
        return [bed for garden in self.gardens for bed in garden.beds]

    @property
    def barrows(self):
        return self.count("wheelbarrow")

    def count(self, tool):
        """How many of a tool were made."""
        return sum(shop.made[tool] for shop in self.workshops)

    @property
    def solid(self):
        return tuple(circle for place in self.places for circle in place.solid)

    # --- orders of the player

    def refusal(self, place, items, plants, agents):
        """Why a place cannot stand there, or None."""
        terrain = self.terrain
        if any(not EDGE < v < terrain.size_m - EDGE for point in (*place.corners, place.front) for v in point):
            return "outside"
        if any(math.dist(point, (basin.x, basin.z)) < REACH for basin in terrain.basins for point in (*place.corners, place.front)):
            return "taken"
        if not isinstance(place, Mill) and any(terrain.slope(terrain.cell(*point)) > STEEP for point in place.corners):      # a mill stands on the bank itself
            return "steep_place"
        if hasattr(place, "uneven") and place.uneven(terrain):
            return "steep_place"
        if in_hollow(terrain, place.x, place.z):
            return "hollow"
        if any(terrain.cell(*point) in self.paths.closed for point in place.corners):
            return "taken"
        standing = here.HOME, here.CASK, here.COOK, here.FILTER, *(seat[:2] for seat in here.SEATS), *(bed[:2] for bed in here.BEDS), *(other.front for other in self.places)
        if self.covers(place, standing, PASSAGE):
            return "taken"
        if self.covers(place, ((plant.x, plant.z) for plant in plants), .8):
            return "taken"
        if self.covers(place, ((item.x, item.z) for item in items if item.loose), .5):
            return "waste_there"
        if self.covers(place, ((agent.x, agent.z) for agent in agents), .8):
            return "person_there"
        if self.paths.far(place.front) == math.inf:
            return "far_away"
        return "walled" if self.walls(place) else None

    def walls(self, place):
        """Whether nobody could come any more to this place, or to another one near it, once it stands there."""
        size, side, hard = self.terrain.cell_m, self.paths.side, self.paths.hard
        circles = place.solid
        reach = max(place.plan.half) + NEIGHBOUR
        fronts = [place.front, *(other.front for other in self.places if math.dist(other.front, (place.x, place.z)) < reach)]

        def closed(n):
            x, z = (n % side - .5) * size, (n // side - .5) * size
            return not hard[n] or any(math.hypot(x - a, z - b) < radius for a, b, radius in circles)
        for front in fronts:
            start = self.paths.number(front)
            if not hard[start] and front is not place.front:        # it was closed before
                continue
            if closed(start):       # its walls may cover the cell of its own door
                return True
            left, seen = [start], {start}
            while left:
                n = left.pop()
                if math.hypot((n % side - .5) * size - place.x, (n // side - .5) * size - place.z) > reach + 3:
                    break
                for m in (n + 1, n - 1, n + side, n - side):
                    if m not in seen and not closed(m):
                        seen.add(m)
                        left.append(m)
            else:
                return True
        return False

    @staticmethod
    def covers(place, points, margin):
        solid = place.solid
        return any(math.dist(point, (x, z)) < radius + margin for point in points for x, z, radius in solid)

    def order(self, shop, name):
        """Have something made, after the boards it needs when there are not enough of them. Whether it was accepted."""
        def spare(kind):
            coming = sum(RECIPES[order].outputs.get(kind, 0) for order in shop.orders)
            return coming - shop.needed(kind) + shop.free(kind) + sum(place.available(kind) for place in self.places if place is not shop)

        lacking = [kind for kind, kg in RECIPES[name].inputs.items() if kind in RECIPES and spare(kind) < kg]
        accepted = len(shop.orders) + len(lacking) < LONGEST and all([shop.order(kind) for kind in (*lacking, name)])
        if accepted and name == "filter":       # nobody waits for a drink
            shop.hurry(FILTERING)
        return accepted

    def order_boards(self):
        """Have the boards made which the sites lack, as far as a workshop takes the orders."""
        if self.workshops:
            shop, made = self.workshops[0], RECIPES["board"].outputs["board"]
            coming = sum(place.available("board") for place in self.places) + made * sum(shop.orders.count("board") for shop in self.workshops)
            short = sum(site.missing.get("board", 0) - site.awaited.get("board", 0) for site in self.sites) - coming
            while short > 0 and self.order(shop, "board"):
                short -= made

    def enough(self, name):
        """Whether the camp has what a recipe takes, or can make it."""
        return all(sum(place.held.get(kind, 0) for place in self.places) >= kg or kind in RECIPES and self.enough(kind)
                   for kind, kg in RECIPES[name].inputs.items())

    def add(self, place):
        self.places.append(place)
        self.changes += 1

    def remove(self, place):
        self.places.remove(place)
        self.changes += 1

    # --- where things go

    def rooms(self, kind):
        """[(place, room)] for what is picked up, the best places first: a sorting area, a site or a workshop which needs it, a storage area, the depot."""
        found = [(place, place.room_for(kind)) for place in self.places if place is not self.depot and (place.kind != "storage" or not place.built)]
        found.sort(key=lambda pair: pair[0].kind not in ("washer", "recycler", "vault"))         # the one sorts by itself, the other is made for what is dangerous
        return [pair for pair in found if pair[1] > 0] + [(place, place.room_for(kind)) for place in self.stores]

    def store(self, kind, kg, point):
        """Where to leave a piece found at a point, or None."""
        rooms = [(place, room) for place, room in self.rooms(kind) if room >= kg]
        if not rooms:
            return None
        if rooms[0][0].kind != "storage" or not rooms[0][0].built:
            return rooms[0][0]
        return min((place for place, _ in rooms if place is not self.depot), key=lambda place: math.dist(point, place.front))

    def source(self, kind, target, places):
        """The haul of a kind to a place, from the place which has most of it, or None."""
        source = max((place for place in places if place is not target), key=lambda place: place.available(kind), default=None)
        kg = min(CARRY, target.room_for(kind), source.available(kind)) if source else 0
        return Haul(kind, kg, source, target) if kg > 0 else None

    # --- work

    def raise_sites(self, sites, tools):
        """Bring to these sites what they lack, then build them. `tools` can be taken: name -> tasks."""
        built, kept = [place for place in self.places if place.built], self.for_filter
        for site in sites:
            for kind in (kind for kind in site.missing if kind not in kept):
                if haul := self.source(kind, site, built):
                    return haul
        for site in sites:
            work = Till if isinstance(site, (Garden, Field)) else Build
            if any(work.tool_for in tasks for tasks in tools.values()):
                if not site.missing and site.done + site.under_way < site.plan.effort:
                    if point := self.beside(site, (site.done + site.under_way) // STINT):
                        return work(site, *point, min(STINT, site.plan.effort - site.done - site.under_way))
        return None

    @property
    def for_filter(self):
        """The kinds an ordered water filter still lacks: nothing else takes them."""
        return {kind for shop in self.workshops if "filter" in shop.orders for name in FILTERING if name in shop.orders
                for kind in RECIPES[name].inputs if kind not in RECIPES and shop.lacking(kind)}

    @property
    def short_for_filter(self):
        """Those of them which no place can give: what lies on the ground is collected first."""
        return {kind for kind in self.for_filter if not any(place.available(kind) for place in self.places)}

    def to_filter(self):
        """What the next water filter waits for, or None."""
        built = [place for place in self.places if place.built]
        return next(filter(None, (self.serve(shop, built) for shop in self.workshops if "filter" in shop.orders)), None)

    def to_dig(self, tools):
        """A part of a basin to dig, or None."""
        if any("dig" in tasks for tasks in tools.values()):
            for basin in self.terrain.basins:
                if basin.done + basin.under_way < basin.effort:
                    if point := self.beside(basin, (basin.done + basin.under_way) // STINT, DIGGING):
                        return Dig(basin, *point, min(STINT, basin.effort - basin.done - basin.under_way))
        return None

    def urgent(self, tools):
        """The buildings, then what is made and sorted, or None."""
        if work := self.raise_sites([site for site in self.sites if not isinstance(site, (Garden, Field))], tools):
            return work
        built = [place for place in self.places if place.built]
        for shop in self.workshops:
            if work := self.serve(shop, built):
                return work
        for area in built:
            if area.kind in ("sorting", "craft_shop", "recycler", "mechanic") and area.room < CROWDED and (haul := self.empty(area)):
                return haul
        if market := next((place for place in built if place.kind == "market"), None):
            for kind in market.wanted:
                if haul := self.source(kind, market, built):
                    return haul
        for place in built:
            if place.kind == "vault":
                for kind in VAULTED:
                    if haul := self.source(kind, place, [other for other in built if other.kind != "vault"]):
                        return haul
            if place.kind == "composter" and sum(other.available("organic_waste") for other in built) > KEPT and (haul := self.source("organic_waste", place, built)):
                return haul
            if isinstance(place, Washer) and (haul := self.source("soiled_earth", place, [other for other in built if not isinstance(other, Washer)])):
                return haul
            if isinstance(place, Mill) and (haul := self.source("grain", place, [other for other in built if not isinstance(other, Mill)])):
                return haul
            if isinstance(place, Bakery) and (work := self.serve(place, built)):
                return work
        areas = [place for place in built if place.kind == "sorting"]
        for area in areas:
            if not area.busy and area.free("mixed_waste") >= LOT:
                return Sort(area)
            if not area.busy and not area.awaited.get("mixed_waste") and (haul := self.source("mixed_waste", area, self.stores)):
                return haul
        return None

    def serve(self, shop, built):
        """What the orders of a workshop wait for: the hands or the materials."""
        if shop.ready:
            return Craft(shop, shop.ready)
        return next(filter(None, (self.source(kind, shop, built) for kind in shop.wanted)), None)

    def to_tend(self):
        """A bed to harvest or to sow, or None."""
        for garden in self.gardens:
            coming = YIELD * sum(bed.busy and bed.ripe for bed in garden.beds)
            for number, bed in enumerate(garden.beds):
                if bed.busy or bed.sown and not (bed.ripe and garden.total + coming + YIELD <= garden.capacity):
                    continue
                if stand := next((point for point in bed.stands if self.paths.far(point) < math.inf), None):
                    return (Harvest if bed.ripe else Sow)(garden, number, *stand)
        return None

    def spare(self):
        """What is done when nothing else is: bring the mixed waste to be sorted, finish it, and store what is sorted or made."""
        for area in self.places:
            if area.built and area.kind in ("sorting", "recycler"):
                if haul := self.source("mixed_waste", area, self.stores):
                    return haul
                if area.kind == "sorting" and not area.busy and area.free("mixed_waste"):      # the end of the waste, less than a lot
                    return Sort(area, area.free("mixed_waste"))
            if area.built and area.kind in ("sorting", "recycler", "craft_shop", "mechanic", "garden", "pen", "market", "composter", "mill", "bakery", "field", "washer") and not area.belted and (haul := self.empty(area)):
                return haul
        return None

    def empty(self, area):
        """Bring the largest heap of a sorting area or a workshop to a storage area."""
        kinds = sorted((kind for kind in area.held if kind != "mixed_waste"), key=area.available, reverse=True)
        for store in self.stores[:-1]:
            for kind in kinds[:1]:
                if haul := self.source(kind, store, [area]):
                    return haul
        return None

    def beside(self, site, number, nearest=2.4):
        """The point of the next stint: each is done a little further around the site."""
        for turn in range(8):
            angle = (number * 3 + turn) * math.tau / 8
            for k in range(9):
                away = nearest + .3 * k
                point = site.at(away * math.sin(angle), away * math.cos(angle))
                if self.paths.far(point) < math.inf:
                    return point
        return None

    @property
    def wanting(self):
        """Whether a site or a workshop waits for materials which nobody has."""
        asked = [(site, kind) for site in self.sites for kind in site.missing] + [(shop, kind) for shop in self.workshops for kind in shop.wanted]
        return any(place.room_for(kind) > 0 and not any(other.available(kind) > 0 for other in self.places) for place, kind in asked)

    @property
    def scarce(self):
        """The kinds a site or a workshop waits for, which nobody has."""
        asked = [(site, kind) for site in self.sites for kind in site.missing] + [(shop, kind) for shop in self.workshops for kind in shop.wanted]
        return list(dict.fromkeys(kind for place, kind in asked if place.room_for(kind) > 0 and not any(other.available(kind) > 0 for other in self.places)))

    @property
    def total(self):
        """kg in all the places, without what the buildings are made of."""
        return sum(place.total for place in self.places)

    @property
    def capacity(self):
        return sum(place.capacity for place in self.places if place.built)
