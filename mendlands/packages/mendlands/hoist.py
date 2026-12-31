"""The old tank at the foot of the cliff. A gantry is built above it, then it is raised in one of three ways: with the winch of the truck,
with the tub of the wagon full of rubble as a counterweight, or by hand with a tackle. The physics tells how it goes, see hoist_view.py;
what each way takes and what it gives is here."""
from .places import Place
from .workshop import new_place

GANTRY = 176., 127.6, 3.14159265     # x, z and turn: its beam goes over the edge
TIP = 176., 135.5           # end of the beam, where the cable comes down
TANK = 177.0, 139.3         # where the tank lies at first
RAISED = (170., 120.), (164., 122.), (184., 114.), (158., 124.)        # where it is put once it is up, the first free place
RIM, FOOT = 36.3, 28.6      # altitudes of the edge and of the bench under it
HIGH = 5.6                  # metres of the beam above the edge
MASS = 620                  # kg of the tank
TUB, HEAP, MOST = 180, 100, 9       # kg of the empty tub, of a heap of rubble, and heaps it holds
ARMS = 280                  # newtons somebody pulls with
LOSS = .95                  # what a turn of the rope over a sheave leaves of the force
RATIOS = 2, 4, 6            # strands of the tackle
WAYS = "winch", "weight", "arms"
MEND = {"scrap_metal": 6}   # kg to put a broken cable right
STALE = 1.5                 # m³ of water left in it


class Hoist:
    kind = "hoist"              # name of its window, see Game.windows

    def __init__(self, town):
        self.town = town
        self.winch = self.tub = False       # taken from the truck and from the wagon
        self.heaps, self.ratio = 3, RATIOS[0]       # chosen by the player
        self.broken = False         # the cable
        self.up = False
        self.news = None

    @property
    def gantry(self):
        """The gantry or its site, or None."""
        return next((place for place in self.town.yard.places if place.kind == "gantry"), None)

    def build(self):
        """Have the gantry built, at the only place where it is of use."""
        if not self.gantry and not self.up:
            self.town.yard.add(Place("gantry", *GANTRY))
            self.town.yard.order_boards()
            self.town.open_ground()

    @property
    def force(self):
        """Newtons all the inhabitants pull with."""
        return len(self.town.agents) * ARMS * self.ratio * LOSS ** self.ratio

    @property
    def counterweight(self):
        return TUB + HEAP * self.heaps

    def lacks(self, way):
        """Name, in the texts, of what a way still asks for, or None."""
        if self.up:
            return "tank_is_up"
        if not self.gantry or not self.gantry.built:
            return "needs_gantry"
        if self.broken:
            return "needs_cable"
        if way == "winch" and not self.winch:
            return "needs_winch"
        if way == "weight" and not self.tub:
            return "needs_tub"
        if way == "arms" and self.town.sleeping:
            return "needs_day"
        return None

    def mend(self):
        """Put the cable right, with scrap of the stores. Whether there was enough."""
        source = next((place for place in self.town.yard.places if place.built and all(place.available(kind) >= kg for kind, kg in MEND.items())), None)
        if not source or not self.broken:
            return False
        for kind, kg in MEND.items():
            source.promise(kind, kg)
            source.take(kind, kg)
        self.broken = False
        return True

    def fail(self):
        """The cable has given way: the tank is down again, a little more dented."""
        self.broken, self.news = True, ("cable_broke", 0)

    def succeed(self):
        """The tank stands on the plateau: it is a reserve of water like the others."""
        town = self.town
        self.up = True
        self.news = "tank_raised", 0
        town.records["raised"] += 1
        places = [new_place("big_tank", x, z, 0., (), 0, STALE) for x, z in RAISED]
        found = next((place for place in places if not any(point in town.paths.closed for point in map(lambda corner: town.terrain.cell(*corner), place.corners))
                      and not town.yard.covers(place, [(plant.x, plant.z) for plant in town.plants], .5)), places[0])
        town.yard.add(found)
        town.open_ground()

    # --- saved games

    def pack(self):
        return [self.winch, self.tub, self.heaps, self.ratio, self.broken, self.up]

    def restore(self, saved):
        self.winch, self.tub, self.heaps, self.ratio, self.broken, self.up = saved
        if self.ratio not in RATIOS or not 0 <= self.heaps <= MOST:
            raise ValueError("Unknown hoist")
