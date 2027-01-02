"""The energy of the camp, in kWh: bought from the trader or given by the sun, kept as charged batteries, then used by the engines."""
import math

from .chores import Water
from .clock import MINUTES_PER_TICK
from .land import here
from .mill import MOST, POWER

FIRST = 20.             # kWh the founders bring
KEEPS, MORE = 40., 40.  # the most the camp keeps, and what each solar roof adds
WHEEL = 4.              # kW of a wheel on a stream which runs
BATTERY_HOLDS = 80.     # kWh of a large battery
PEAK = 6.               # kW of a solar roof at noon
CLOUDS = .25            # part of the sun through a rain or a sandstorm
RISES, SETS = 6., 20.   # hours
BATTERY = 20.           # kWh somebody carries at once
LEAST = 5.              # kWh worth a walk
PLUG = 10.              # kW an engine takes in its garage
INSIDE = 9.             # metres from a garage to an engine which is plugged in


class Supply(Water):
    """A charged battery to bring to an engine at rest."""
    kg = 10             # of what hands sort in the same time

    def __init__(self, energy, engine, x, z, load=0., full=False):
        self.energy, self.engine, self.x, self.z, self.load, self.full = energy, engine, x, z, load, full
        self.shore = here.HOME
        self.faces = engine.spot

    def pack(self):
        return ["supply", self.engine.name, self.x, self.z, self.load, self.full]

    def begin(self):
        self.engine.supplied = True

    def fill(self):
        self.load, self.full = min(BATTERY, self.energy.stock), True
        self.energy.stock -= self.load

    def give_up(self):
        self.engine.supplied = False
        self.energy.stock += self.load
        self.load = 0.

    def finish(self):
        """What the engine has no room for comes back in the battery."""
        self.engine.supplied = False
        used = min(self.load, self.engine.tank - self.engine.energy)
        self.engine.energy += used
        self.energy.stock += self.load - used


class Energy:
    def __init__(self, town):
        self.town = town
        self.stock = FIRST

    @property
    def roofs(self):
        return sum(place.built and place.kind == "solar" for place in self.town.yard.places)

    @property
    def fields(self):
        """Roofs, and the old solar field once it is repaired."""
        return self.roofs + self.town.machines.panels.works

    def count(self, kind):
        return sum(place.built and place.kind == kind for place in self.town.yard.places)

    @property
    def nominal(self):
        """kW at best."""
        return PEAK * self.fields + (WHEEL * self.count("wheel") + POWER * self.count("mill")) * self.town.terrain.flowing

    @property
    def capacity(self):
        return KEEPS + MORE * self.fields + BATTERY_HOLDS * self.count("battery")

    @property
    def power(self):
        """kW which come from the sun and from the water now."""
        town = self.town
        height = math.sin(math.pi * (town.hour - RISES) / (SETS - RISES)) if RISES < town.hour < SETS else 0.
        return PEAK * self.fields * height * (CLOUDS if town.rain or town.storm > .3 else 1.) + self.water

    @property
    def water(self):
        """The same from the stream: the wheels follow its flow, and the mills which have nothing to grind."""
        share = self.town.river.share
        return WHEEL * self.count("wheel") * min(MOST, share) + sum(place.gives(share) for place in self.town.yard.places if place.kind == "mill" and share)

    def add(self, kwh):
        """What does not fit in the batteries is lost, but nothing which was already there."""
        self.stock = max(self.stock, min(self.capacity, self.stock + kwh))

    def use(self, kwh):
        """What the halls and the belts take."""
        self.stock = max(0., self.stock - kwh)
        self.town.records["energy_used"] += kwh

    def step(self):
        hours = MINUTES_PER_TICK / 60
        self.add(self.power * hours)
        garages = [place for place in self.town.yard.places if place.built and place.kind == "garage"]
        for engine in self.town.machines.engines:
            if engine.works and not engine.running and any(math.dist(engine.spot, (place.x, place.z)) < INSIDE for place in garages):
                taken = min(PLUG * hours, self.stock, engine.tank - engine.energy)
                engine.energy += taken
                self.stock -= taken

    def to_supply(self, agent):
        """A battery to bring to an engine which is low, or None."""
        if self.stock < LEAST:
            return None
        for engine in self.town.machines.engines:
            if engine.works and engine.fitted and not engine.running and not engine.driver and not engine.supplied and engine.energy < engine.tank / 2:
                if engine.in_reach(agent, stand := engine.beside(*engine.spot, engine.away / 2 + .4)):
                    return Supply(self, engine, *stand)
        return None
