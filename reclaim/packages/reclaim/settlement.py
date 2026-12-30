"""The inhabitants and their work: they collect the waste the player marked, carry it to the depot,
take ruins apart, and plant."""
import math
from itertools import chain
from random import Random

from .agents import CARRY, NAMES, TOOLS, WALK, Agent
from .camp import BEDS, HOME, SEATS, closed_cells
from .clock import MINUTES_PER_TICK
from .debris import scatter_debris
from .nature import Nature
from .navigation import Paths
from .planting import Spot
from .ruins import RUINS
from .salvage import pieces
from .stock import Stock

NEARBY = 40.                            # metres to the next piece of a same trip
WORK_HOURS = ((8, 12), (13, 17))
NIGHT = 22, 6
LONG_WAY = 100.                         # metres from home: from there, nobody comes back for a break
LEAVING = 1.                            # hours after the beginning of the day during which they leave for the furthest places
ARM = .8                                # metres between somebody and the waste they collect
CAPACITY = 250                          # kg in the first depot
START_STOCK = {"scrap_wood": 30, "scrap_metal": 12, "gravel": 12}


class Settlement:
    def __init__(self, terrain, seed):
        self.terrain = terrain
        self.paths = Paths(terrain, HOME, closed_cells(terrain))
        self.nature = Nature(terrain, seed)
        self.spots = []         # where seeds are to be planted
        self.items = scatter_debris(terrain, self.paths, seed)
        self.items += pieces(terrain, self.paths, seed, len(self.items))
        self.holding = [0] * len(RUINS)         # kg which still hold to each ruin
        self.count_ruins()
        self.whole = tuple(self.holding)        # the same when nothing is taken apart
        self.depot = Stock(CAPACITY, START_STOCK)
        self.tools = dict.fromkeys(TOOLS)       # who has each of them
        self.agents = [Agent(n, name, *SEATS[n]) for n, name in enumerate(NAMES)]
        self.minutes = 0
        self.reason = None      # why marked waste waits
        self.changes = 0        # grows when the waste on the ground changes

    # --- orders of the player

    def mark(self, item, wanted=True):
        """Ask for a piece of waste to be collected, or take the order back."""
        if item.gone or item.marked == wanted:
            return
        item.marked = wanted
        self.changes += 1
        if not wanted and item.agent is not None:
            agent = self.agents[item.agent]
            self.release(agent)
            self.choose(agent)
        self.reason = self.why()

    def brush(self, a, b, radius, wanted=True):
        """Mark all the waste closer than `radius` to the line between two points."""
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = dx * dx + dz * dz or 1.
        for item in filter(lambda item: item.loose, self.items):
            x, z = item.x - a[0], item.z - a[1]
            t = min(1., max(0., (x * dx + z * dz) / length))
            if math.hypot(x - t * dx, z - t * dz) < radius:
                self.mark(item, wanted)

    def take_apart(self, ruin, wanted=True):
        """Ask for a ruin to be taken apart, or take the order back. Its pieces are then collected."""
        for item in self.items:
            if item.ruin == ruin:
                self.mark(item, wanted)

    def ordered(self, ruin):
        """Whether a ruin is to be taken apart."""
        return any(item.ruin == ruin and item.marked for item in self.items)

    def sow(self, kind, x, z):
        """Ask for a seed to be planted. Why it cannot be, or None."""
        cell = self.terrain.cell(x, z)
        if not self.nature.seeds.get(kind):
            return "no_seed"
        if cell in self.paths.closed:
            return "taken"
        refusal = self.nature.refusal(kind, x, z, [(spot.kind, *spot.place) for spot in self.spots])
        if refusal:
            return refusal
        if self.paths.far((x, z)) == math.inf:
            return "far_away"
        self.nature.seeds[kind] -= 1
        self.spots.append(Spot(kind, x, z))
        self.reason = self.why()
        return None

    def leave_bare(self, x, z, radius):
        """Take back the orders to plant around a point, with their seeds."""
        for spot in [spot for spot in self.spots if math.dist(spot.place, (x, z)) < radius]:
            self.spots.remove(spot)
            self.nature.seeds[spot.kind] += 1
            if spot.agent is not None:
                agent = self.agents[spot.agent]
                self.release(agent)
                self.choose(agent)
        self.reason = self.why()

    def count_ruins(self):
        """Weigh what is left of the ruins. The ground is free where nothing is."""
        holding = [0] * len(RUINS)
        for item in self.items:
            if item.ruin is not None:
                holding[item.ruin] += item.kg
        gone = [n for n, kg in enumerate(holding) if not kg and self.holding[n]]
        self.holding = holding
        return gone

    @property
    def gone_ruins(self):
        return [n for n, (kg, whole) in enumerate(zip(self.holding, self.whole)) if whole and not kg]

    def open_ground(self):
        """Let people walk where ruins were, and not where the water has risen."""
        self.paths.closed = frozenset(closed_cells(self.terrain, self.gone_ruins))
        self.paths.update()

    def free_waste(self):
        """Move the waste nobody can reach to the nearest place where somebody can, as in a game saved before a ruin was there."""
        for item in self.items:
            if not item.gone and self.paths.far((item.x, item.z)) == math.inf:
                around = ((item.x + away * math.sin(k * .7), item.z + away * math.cos(k * .7)) for away in range(1, 30) for k in range(9))
                item.x, item.z = next((point for point in around if self.paths.far(point) < math.inf), (item.x, item.z))

    # --- time

    @property
    def hour(self):
        return self.minutes / 60 % 24

    @property
    def working(self):
        return any(start <= self.hour < end for start, end in WORK_HOURS)

    @property
    def sleeping(self):
        return self.hour >= NIGHT[0] or self.hour < NIGHT[1]

    @property
    def fire(self):
        """Whether the fire of the camp is lit: around the meals and at night."""
        return not self.working

    def busy(self, agent):
        """Whether somebody goes on with the work: all of them in working hours, those far from home until the evening."""
        return self.working or not self.sleeping and self.paths.far((agent.x, agent.z)) > LONG_WAY

    def back_in_time(self, item, away=0.):
        """Whether waste at `away` metres can be collected and brought home before the night. For what is too far for a day,
        whether it is early enough: they leave in the morning, work until the evening and come back at night."""
        kg_an_hour = min(speed for speed, kinds in TOOLS.values() if item.task in kinds)
        home, an_hour, work = self.paths.far((item.x, item.z)), WALK * 60 / MINUTES_PER_TICK, item.kg / kg_an_hour
        if WORK_HOURS[0][0] + LEAVING + 2 * home / an_hour + work < NIGHT[0]:
            return self.hour + (away + home) / an_hour + work < NIGHT[0]
        return self.hour < (WORK_HOURS[0][0] + LEAVING if away > LONG_WAY else WORK_HOURS[-1][1])

    def step(self, minutes):
        """One tick, which ends at this minute of the game."""
        self.minutes = minutes
        if self.paths.version != self.terrain.version:
            self.follow_relief()
        if self.nature.step(minutes, self.paths.closed):
            self.open_ground()
        for agent in self.agents:
            self.act(agent)
        self.reason = self.why()

    def act(self, agent):
        if agent.state in ("fetch", "walk") and not self.busy(agent):
            self.release(agent)
            self.choose(agent)
        if agent.route:
            agent.before = agent.along
            if agent.along < agent.route.length:
                agent.along = min(agent.route.length, agent.along + WALK)
                agent.x, agent.z, agent.heading = agent.route.at(agent.along)
            else:
                self.arrive(agent)
        elif agent.state == "work":
            agent.done += TOOLS[agent.tool][0] * MINUTES_PER_TICK / 60
            if agent.done >= agent.item.kg:
                self.pick_up(agent)
        else:
            self.choose(agent)

    def arrive(self, agent):
        agent.route = None
        if agent.state == "fetch":
            agent.ready = True
            self.go(agent, "walk", (agent.item.x, agent.item.z))
        elif agent.state == "walk":
            agent.state, agent.done = "work", 0.
        elif agent.state == "deliver":
            self.depot.receive(agent.load)
            self.tools[agent.tool] = None
            agent.load, agent.tool, agent.ready = {}, None, False
            self.choose(agent)
        else:
            agent.state = "rest"
            agent.heading = agent.goal[2]

    def pick_up(self, agent):
        """The work on a piece is done: it is on the back, or only off its ruin."""
        item, agent.item = agent.item, None
        if isinstance(item, Spot):
            self.spots.remove(item)
            self.nature.plant(item.kind, item.x, item.z, Random(self.minutes * 7 + agent.id))
            self.choose(agent)
            return
        if item.ruin is not None:
            item.ruin = item.agent = None
            self.changes += 1
            if self.count_ruins():
                self.open_ground()
            self.choose(agent)
            return
        item.gone, item.agent, item.marked = True, None, False
        agent.load[item.kind] = agent.load.get(item.kind, 0) + item.kg
        self.changes += 1
        self.choose(agent)

    def release(self, agent):
        """Give up the piece of waste in charge, which stays on the ground."""
        if agent.item:
            if agent.item.loose:
                self.depot.forget(agent.item.kg)
            agent.item.agent = agent.item = None

    # --- decisions

    def choose(self, agent):
        """Next thing to do for somebody free, wherever they stand."""
        if self.busy(agent):
            found = self.best(agent)
            if found:
                agent.item, tool = found
                agent.item.agent = agent.id
                if agent.item.loose:
                    self.depot.expect(agent.item.kg)
                if agent.tool is None:
                    agent.tool, self.tools[tool] = tool, agent.id
                if agent.ready:
                    self.go(agent, "walk", (agent.item.x, agent.item.z))
                else:
                    self.go(agent, "fetch", HOME)
                return
        if agent.tool:
            self.go(agent, "deliver", HOME)
            return
        place = (BEDS if self.sleeping else SEATS)[agent.id]
        if agent.goal != place or agent.state != "rest":
            if math.dist((agent.x, agent.z), place[:2]) < .1:
                agent.goal, agent.state, agent.route, agent.heading = place, "rest", None, place[2]
            else:
                self.go(agent, "home", place)

    def best(self, agent):
        """The nearest marked waste, piece of a ruin or place to plant this person can take now, with the tool for it."""
        tools = [agent.tool] if agent.tool else sorted((t for t, owner in self.tools.items() if owner is None),
                                                       key=lambda t: -TOOLS[t][0])
        room = min(CARRY - agent.carried, self.depot.room)
        at_home = self.paths.far((agent.x, agent.z)) < LONG_WAY
        found, nearest = None, NEARBY if agent.load else math.inf
        for item in chain(self.items, self.spots):
            if not item.marked or item.agent is not None or item.loose and item.kg > room:
                continue
            tool = next((t for t in tools if item.task in TOOLS[t][1]), None)
            if tool is None or self.paths.far((item.x, item.z)) == math.inf:
                continue
            away = math.dist((item.x, item.z), (agent.x, agent.z))
            if away < nearest and self.back_in_time(item, self.paths.far((item.x, item.z)) if at_home else away):
                found, nearest = (item, tool), away
        return found

    def go(self, agent, state, place):
        """Leave for a place. Without a way there, the relief being what it is, the person stays."""
        route = self.paths.route((agent.x, agent.z), place[:2])
        agent.goal = place
        if route:
            route.short = ARM if state == "walk" else 0.
            agent.state, agent.route, agent.along, agent.before = state, route, 0., 0.
        else:
            self.release(agent)
            agent.state, agent.route = "stuck", None

    def follow_relief(self):
        """The ground has changed: look for the ways again."""
        self.paths.update()
        for agent in self.agents:
            if agent.route:
                self.go(agent, agent.state, agent.goal)

    def why(self):
        """Why no more marked waste is collected, or None when all goes well."""
        waiting = [item for item in chain(self.items, self.spots) if item.marked and item.agent is None]
        if not waiting:
            return None
        if not self.working:
            return "after_hours"
        reached = [item for item in waiting if self.paths.far((item.x, item.z)) < math.inf]
        if not reached:
            return "no_way"
        if all(item.loose for item in reached) and self.depot.room < min(item.kg for item in reached):
            return "full"
        if not any(self.back_in_time(item, self.paths.far((item.x, item.z))) for item in reached):
            return "too_late"
        return None

    # --- figures

    @property
    def plants(self):
        return self.nature.plants

    @property
    def left(self):
        """kg of waste on the ground."""
        return sum(item.kg for item in self.items if item.loose)

    @property
    def carried(self):
        return sum(agent.carried for agent in self.agents)
