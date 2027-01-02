"""Newcomers: every two days a few people come along the edge of the map, when there is a bed, water and work for them."""
from random import Random

from .agents import MOST, NAMES, Agent
from .drinking import NEED
from .halls import BEDS as BEDS_OF_HALL
from .land import here
from .meals import HOURS
from .places import SLEEPERS

EVERY = 2 * 1440        # minutes between two arrivals
HOUR = 9 * 60           # minute of the day when they come
GROUP = 3               # people at most at once
AHEAD = 3               # days of water and food there must be, newcomers included
APART = 1.2             # metres between two of them


class Arrivals:
    def __init__(self, town):
        self.town = town
        self.welcome = True     # the player lets people come
        self.news = ()          # names of those who have just come

    # --- where they sleep

    @property
    def shelters(self):
        return [place for place in self.town.yard.places if place.built and place.kind in ("shelter", "quarters")]

    @property
    def beds(self):
        return len(here.BEDS) + sum(map(self.sleepers, self.shelters))

    @staticmethod
    def sleepers(shelter):
        return BEDS_OF_HALL if shelter.kind == "quarters" else SLEEPERS * (1 + shelter.improved)

    def bed(self, number):
        """(x, z, turn) where somebody spends the night: a tent, or the door of a shelter which hides them."""
        if number < len(here.BEDS):
            return here.BEDS[number]
        number -= len(here.BEDS)
        for shelter in self.shelters:
            if number < self.sleepers(shelter):
                break
            number -= self.sleepers(shelter)
        else:                       # nowhere: by the fire
            return here.SEATS[number % len(here.SEATS)]
        return *shelter.front, shelter.turn

    def indoors(self, agent):
        """Whether somebody sleeps in a shelter, out of sight."""
        return agent.id >= len(here.BEDS) and agent.state == "rest" and self.town.sleeping and agent.goal == self.bed(agent.id)

    # --- who can come

    @property
    def water(self):
        """m³ the camp can drink: the barrels count only with a filter."""
        drinking = self.town.drinking
        filtered = drinking.media > 0 or self.town.yard.count("filter")
        return drinking.cask + drinking.clear + (self.town.watering.barrels.volume if filtered else 0.)

    @property
    def needed(self):
        """m³ of water for one more person to come."""
        return (len(self.town.agents) + 1) * NEED * AHEAD

    @property
    def rations(self):
        """Portions for one more person to come."""
        return (len(self.town.agents) + 1) * len(HOURS) * AHEAD

    @property
    def work(self):
        """Whether something is left to do."""
        town = self.town
        return (any(item.marked for item in town.items) or bool(town.spots or town.yard.sites) or any(not basin.dug for basin in town.terrain.basins)
                or any(shop.orders for shop in town.yard.workshops) or any(place.held.get("mixed_waste") for place in town.yard.places))

    @property
    def conditions(self):
        """{name in the texts: whether it is met}"""
        return {"free_bed": self.beds > len(self.town.agents), "enough_water": self.water >= self.needed, "enough_food": self.town.meals.food >= self.rations, "enough_work": self.work}

    @property
    def full(self):
        return len(self.town.agents) >= MOST

    @property
    def room(self):
        """How many people can come now."""
        if self.full or not self.welcome or not all(self.conditions.values()):
            return 0
        here = len(self.town.agents)
        return min(GROUP, MOST - here, self.beds - here, int(self.water / (NEED * AHEAD) + 1e-9) - here, int(self.town.meals.food / (len(HOURS) * AHEAD) + 1e-9) - here)

    @property
    def wait(self):
        """Minutes until the next arrival. None comes in the first two days."""
        return EVERY - (self.town.minutes - HOUR) % EVERY if self.town.minutes >= HOUR else EVERY + HOUR - self.town.minutes

    # --- time

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        if minutes > HOUR and (minutes - HOUR) % EVERY == 0 and self.room:
            count = Random(self.town.nature.seed * 31 + minutes).randint(1, self.room)
            self.news = tuple(self.enter(n) for n in range(count))

    def enter(self, line):
        """Somebody comes on the map and walks to the fire. Gives their name."""
        town, agent = self.town, self.add()
        agent.x, agent.z = here.ENTRY[0], here.ENTRY[1] + APART * line
        town.go(agent, "home", here.SEATS[agent.id])
        return agent.name

    def add(self):
        number = len(self.town.agents)
        self.town.agents.append(Agent(number, NAMES[number], *here.SEATS[number]))
        return self.town.agents[-1]

    # --- saved games

    def restore(self, count, welcome):
        """The people of a saved game, before what they do is read."""
        if not len(here.BEDS) <= count <= min(MOST, self.beds):
            raise ValueError("Unknown people")
        while len(self.town.agents) < count:
            self.add()
        self.welcome = welcome
