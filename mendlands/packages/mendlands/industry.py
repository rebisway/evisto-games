"""What runs by itself in the camp: the recycling centre, and the water which the basin cleans. It also tells which trades are alive."""
import math

from .clock import MINUTES_PER_TICK
from .land import here
from .places import LOT

SORTS = 90.             # kg of mixed waste in an hour
SORTING = 6.            # kW of the recycling centre
SAWS, FASTER = 4., 2.   # kW of the mechanical workshop, and how much faster one works there with them
CLEANS = .45            # m³ of water in an hour for each filter bed
MUD_OF, MUD = 5., 12    # m³ of water which leave some mud, and kg of it
AROUND = 30.            # metres from the basin where the mud is not put away yet
TRADES = {"recycling": "sorted", "mechanics": "kit", "nursery": "saplings", "gardening": "harvested", "carpentry": "board", "composting": "compost"}      # and what they give, see Settlement.records
ALIVE = 3.              # days during which a trade is said to be alive after it has given something
TWO = 2                 # trades for the place to live
LEFT = 1.               # kWh under which there is no energy any more


class Industry:
    def __init__(self, town):
        self.town = town
        self.part = 0.          # kg sorted which do not make a lot yet
        self.water = 0.         # m³ cleaned since the beginning
        self.muds = 0           # heaps of mud so far
        self.last = {}          # trade: [what it had given, minute of the last time]
        self.steady = 0.        # days in a row with energy, food, water and work
        self.running = False    # the recycling centre, for the picture and the sound

    def step(self):
        """One tick."""
        self.sort()
        self.clean()
        town = self.town
        for name, record in TRADES.items():
            given = town.records[record]
            if given != self.last.get(name, [0])[0]:
                self.last[name] = [given, town.minutes]
        fine = town.energy.stock > LEFT and town.energy.nominal > 0 and len(self.alive) >= TWO and not any(agent.hunger for agent in town.agents) and town.drinking.cask + town.drinking.clear > 0
        self.steady = self.steady + MINUTES_PER_TICK / 1440 if fine else 0.

    def sort(self):
        """The recycling centre turns mixed waste into materials, as long as it has energy and room."""
        self.running, hours = False, MINUTES_PER_TICK / 60
        for place in self.town.yard.places:
            if place.kind != "recycler" or place.free("mixed_waste") <= 0 or self.town.energy.stock < SORTING * hours:
                continue
            self.running = True
            self.town.energy.use(SORTING * hours)
            self.part += SORTS * hours
            kg = min(LOT, place.free("mixed_waste"))
            if self.part >= kg:
                self.part -= kg
                place.promise("mixed_waste", kg)
                place.sort(kg)
                self.town.records["sorted"] += kg
                self.town.records["recycled"] += kg

    def clean(self):
        """The filter beds clean the water of the basin, and leave mud."""
        lake = self.town.lake
        if not here.STONE_BANKS or not lake.linked or not lake.full or not lake.beds:
            return
        self.water += CLEANS * lake.beds * MINUTES_PER_TICK / 60
        if self.water >= MUD_OF * (self.muds + 1):
            self.muds += 1
            bed = next(place for place in self.town.yard.places if place.built and place.kind == "filter_bed")
            self.town.drop("soiled_earth", MUD, *bed.front)

    @property
    def alive(self):
        """The trades which have given something in the last days."""
        return [name for name, (_, minute) in self.last.items() if self.town.minutes - minute < ALIVE * 1440]

    @property
    def mud_away(self):
        """Percent of the mud of the water which does not lie near the basin any more."""
        if not self.muds:
            return 0.
        loose = sum(item.kg for item in self.town.items[self.town.scattered:] if item.loose and item.kind == "soiled_earth" and math.dist((item.x, item.z), here.POND) < AROUND)
        return 100 * max(0., 1 - loose / (MUD * self.muds))

    # --- saved games

    def pack(self):
        return [self.part, self.water, self.muds, self.last, self.steady]

    def restore(self, saved):
        self.part, self.water, self.muds, last, self.steady = saved
        self.last = {name: list(kept) for name, kept in last.items()}
        if not self.last.keys() <= TRADES.keys():
            raise ValueError("Unknown trade")
