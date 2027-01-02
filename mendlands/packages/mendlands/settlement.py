"""The inhabitants and their work: they collect the waste the player marked, carry it to the depot,
take ruins apart, build, sort and plant."""
import math
from collections import Counter
from itertools import chain
from random import Random

from . import basins, mill, nursery, removal
from .agents import CARRY, HANDS, NAMES, TO_MAKE, TOOLS, WALK, Agent
from .animals import Animals
from .arrivals import Arrivals
from .belts import Belts
from .camp import closed_cells, solids
from .cereals import Cereals, Stands, by_water
from .chores import Chore, Craft, Dig, Drink, Harvest, Haul, Refill, Sort, Water, facing
from .clock import MINUTES_PER_TICK
from .craters import Craters
from .contracts import Contracts
from .debris import Item, scatter_debris
from .drinking import NEED, PARCHED, SLOWED, WORST, Drinking
from .improvements import IMPROVEMENTS, Works, ease
from .energy import Energy
from .forest import Forest
from .garden import YIELD
from .habitat import Habitat
from .herds import Herds
from .grass import Grass
from .hoist import Hoist
from .industry import FASTER, SAWS, Industry
from .knowledge import Learned
from .lake import Lake
from .leachate import Ditches
from .land import here
from .machines import Machines
from .market import Trade
from .meals import HUNGRY, Meals
from .missions import green
from .mountain import Mountain
from .nature import DAWN, Nature
from .navigation import Paths
from .papers import Papers
from .pipes import SPRAY, Pipes
from .places import PLANS
from .planting import Spot
from .pollution import Soil
from .priorities import Priorities
from .rainwater import CAUGHT as SHED, LIP, receiver
from .relief import Relief
from .reserve import Reserve
from .river import River
from .road import Road, near
from .ruins import TREES
from .salvage import pieces
from .slopes import Slopes
from .trail import Trail
from .washer import Washer
from .watering import Watering
from .weather import BARREL, CAUGHT, LONG, LOST, Weather, raining
from .workshop import RECIPES, new_place
from .yard import Yard
from .zones import Zones

NEARBY = 40.                            # metres to the next piece of a same trip
WORK_HOURS = ((8, 12), (13, 17))
NIGHT = 22, 6
LONG_WAY = 100.                         # metres from home: from there, nobody comes back for a break
LEAVING = 1.                            # hours after the beginning of the day during which they leave for the furthest places
ARM = .8                                # metres between somebody and the waste they collect


class Settlement:
    def __init__(self, terrain, seed):
        self.terrain = terrain
        self.paths = Paths(terrain, here.HOME, closed_cells(terrain, (), here.ZONES))
        self.nature = Nature(terrain, seed)
        self.spots = []         # where seeds are to be planted
        self.items = scatter_debris(terrain, self.paths, seed)
        self.scattered = len(self.items)        # the first ones, which hold to no ruin
        self.items += pieces(terrain, self.paths, seed, len(self.items))
        self.holding = [0] * len(here.RUINS)         # kg which still hold to each ruin
        self.count_ruins()
        self.whole = tuple(self.holding)        # the same when nothing is taken apart
        self.energy = Energy(self)
        self.papers, self.machines, self.hoist = Papers(), Machines(self), Hoist(self)
        self.yard = Yard(terrain, self.paths, here.START_STOCK)
        self.watering = Watering(terrain, self.paths, self.nature, self.yard)
        self.pipes = Pipes(terrain, self.paths, self.watering, self.yard, lambda: self.machines.pump.works, lambda: self.machines.pump.powered)
        self.drinking = Drinking(self.watering, self.yard, self.pipes.beside)
        self.tools = dict.fromkeys(TOOLS)       # who has each of them
        self.agents = [Agent(n, name, *here.SEATS[n]) for n, name in enumerate(NAMES[:len(here.BEDS)])]
        self.road, self.soil, self.lake = Road(lambda: self.items), Soil(), Lake(terrain, self.nature, self.yard)
        self.slopes = Slopes(terrain, self.nature, self.lake)
        self.mountain = Mountain(terrain, self.nature)
        self.ditches = Ditches(self.mountain, self.lake)
        self.cereals, self.river = Cereals(self), River(self.lake)
        self.stands = Stands(self.cereals)
        self.zones, self.trail, self.craters = Zones(self), Trail(), Craters(terrain)
        self.grounds = self.ditches, self.river, self.stands, self.zones, self.road, self.soil, self.slopes, self.lake, self.trail, self.mountain
        self.trade, self.contracts = Trade(self), Contracts(self)
        self.animals = Animals(self)
        self.meals = Meals(self)
        self.grass, self.herds, self.forest = Grass(self), Herds(self), Forest(self)
        self.weather = Weather(self)
        self.relief = Relief(self)
        self.priorities = Priorities()
        self.reserve = Reserve(self)
        self.habitat = Habitat(self)
        self.belts, self.industry = Belts(self), Industry(self)
        self.arrivals = Arrivals(self)
        self.learned = Learned(self)
        self.records = Counter()        # kg sorted, and kg or number of each thing made, since the beginning
        self.minutes = 0
        self.first_green = green(self)  # m² of meadow and of wood which were there at first
        for kind, x, z, turn in here.START_PLACES:
            self.yard.add(new_place(kind, x, z, turn, (), PLANS[kind].effort))
        if here.START_PLACES:
            self.open_ground()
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
        for number, ruin in enumerate(here.RUINS):       # a dead tree is wood like any other
            if ruin.kind in TREES and self.holding[number] and not (wanted and here.REFUGES and self.reserve.holds(ruin.x, ruin.z)) and math.dist((ruin.x, ruin.z), b) < radius:
                self.take_apart(number, wanted)

    def take_apart(self, ruin, wanted=True):
        """Ask for a ruin to be taken apart, or take the order back. Its pieces are then collected. The dead trees of the reserve stay."""
        if wanted and here.REFUGES and self.reserve.holds(here.RUINS[ruin].x, here.RUINS[ruin].z):
            return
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
        if self.zones.holds(x, z) is not None:
            return "zone_closed"
        if cell in self.paths.closed or near(x, z):
            return "taken"
        if self.soil.soiled(x, z):
            return "soiled"
        if self.mountain.holds(x, z):
            return "under_waste"
        if self.reserve.holds(x, z):
            return "reserved"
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

    def placed(self, kind, x, z, turn):
        """A place to build there. A sheet turns by itself to the water it fills, a mill to the stream."""
        if kind == "mill" and (bank := mill.beside(x, z)):
            return new_place(kind, *bank)
        water = kind == "rain_sheet" and self.receiver(x, z)
        return new_place(kind, x, z, math.atan2(water.x - x, water.z - z) if water else turn)

    def receiver(self, x, z, turn=None):
        """The water a sheet fills from there, or None."""
        return receiver(self.terrain, self.watering.barrels, x, z, turn)

    def refuses(self, place):
        """Why this place cannot be built, or None."""
        if place.kind == "rain_sheet":
            water = self.receiver(place.x, place.z)
            if not water:
                return "sheet_far"
            if place.floor(self.terrain) + LIP < self.pipes.top(water) + .1:
                return "sheet_low"
        if place.kind == "wheel" and not (here.BROOK and min(math.dist((place.x, place.z), piece[:2]) for piece in here.OUTLET) < 9):
            return "wheel_far"
        if place.kind == "mill" and not mill.beside(place.x, place.z):
            return "mill_far"
        if place.kind == "field" and not by_water(place.x, place.z):
            return "field_far"
        if any(self.zones.holds(*point) is not None for point in (*place.corners, place.front)):
            return "zone_closed"
        if place.kind == "filter_bed" and not self.lake.near(place.x, place.z):
            return "bed_far"
        points = *place.corners, place.front
        if any(near(*point) for point in place.corners):
            return "on_road"
        if any(self.soil.soiled(*point) for point in points):
            return "soiled"
        if any(self.reserve.holds(*point) for point in points):
            return "reserved"
        if any(self.mountain.holds(*point, 2.) for point in points):
            return "under_waste"
        if self.yard.covers(place, [spot[0][:2] for spot in self.ditches.spots], .8):
            return "taken"
        if self.yard.covers(place, self.lake.undone, .8):
            return "on_shore"
        return (self.yard.refusal(place, self.items, self.plants + self.spots, self.agents)
                or ("taken" if self.yard.covers(place, self.pipes.steps + self.belts.steps, .3) else None))

    def build(self, kind, x, z, turn):
        """Open a site. Why it cannot be, or None."""
        place = self.placed(kind, x, z, turn)
        refusal = self.refuses(place)
        if refusal:
            return refusal
        self.yard.add(place)
        self.open_ground()
        self.reason = self.why()
        return None

    def works_on(self, place):
        """The improvement of a place which is under way, or None."""
        return next((site for site in self.yard.sites if isinstance(site, Works) and site.target is place), None)

    def improve(self, place):
        """Open the works on a building, and have the boards they lack made. Why they cannot begin, or None."""
        if place.kind not in IMPROVEMENTS or not place.built or place.improved or self.works_on(place):
            return "not_improvable"
        if IMPROVEMENTS[place.kind].knowledge not in self.learned.known:
            return "not_known"
        self.yard.add(Works(place))
        self.yard.order_boards()
        self.reason = self.why()
        return None

    def take_down(self, place):
        """Have a building taken down. Why it cannot be, or None."""
        if refusal := removal.refusal(self, place):
            return refusal
        if not removal.under_way(self, place):
            self.yard.add(removal.Removal(place))
        return None

    def refuses_basin(self, x, z):
        """Why no basin can be dug there, or None."""
        return "zone_closed" if self.zones.holds(x, z, basins.RADIUS) is not None else "on_road" if near(x, z, basins.RADIUS) else "reserved" if self.reserve.holds(x, z, basins.RADIUS) else "on_shore" if any(math.dist((x, z), spot) < basins.REACH for spot in self.lake.undone) else "soiled" if self.soil.soiled(x, z) else "under_waste" if self.mountain.holds(x, z, 7.) else basins.refusal(self, x, z)

    def dig(self, x, z):
        """Ask for a basin. Why it cannot be dug, or None."""
        refusal = self.refuses_basin(x, z)
        if not refusal:
            self.terrain.basins.append(basins.Basin(self.terrain, x, z))
            self.reason = self.why()
        return refusal

    def stop_digging(self, x, z):
        """Take back the order to dig there. What is begun stays as it is."""
        for basin in [basin for basin in self.terrain.basins if not basin.dug and math.dist((basin.x, basin.z), (x, z)) < basins.RADIUS]:
            for agent in self.agents:
                if getattr(agent.item, "site", None) is basin:
                    self.release(agent)
                    agent.route, agent.state = None, "stuck"        # chooses again at the next tick
            basin.effort = basin.done
            # the numbers of the others are only used in the saved games
            if not basin.stage:
                self.terrain.basins.remove(basin)

    def lay(self, points, end=None):
        """Ask for a pipe through these points. Why it cannot be laid, or None."""
        line = self.pipes.drawn(points, end)
        refusal = self.pipes.refusal(line, self.solids)
        if not refusal:
            self.pipes.add(line)
        return refusal

    def take_up(self, x, z):
        """Take back the pipe which passes there, with its pump."""
        self.unlay(self.pipes.near(x, z))

    def unlay(self, line):
        if line:
            for agent in self.agents:
                if getattr(agent.item, "line", None) is line:
                    self.release(agent)
                    agent.route, agent.state = None, "stuck"        # chooses again at the next tick
            self.pipes.remove(line)

    def work_on(self, ground, wanted=True):
        """Ask for the road, the soiled terrace, the slopes or the lake, or take the order back."""
        if ground is self.road:
            ground.order(self, wanted)
        else:
            ground.ordered = wanted
        if not wanted:
            for agent in self.agents:
                if getattr(agent.item, "ground", None) is ground:
                    self.release(agent)
                    agent.route, agent.state = None, "stuck"        # chooses again at the next tick

    @property
    def barren(self):
        """Cells where no wild seed comes up."""
        return self.paths.closed | self.road.cells(self.terrain) | self.soil.cells(self.terrain) | self.reserve.cells() | self.mountain.cells()

    @property
    def standing(self):
        """(metres to keep, points) of what no ground may move under."""
        fronts = here.HOME, here.CASK, here.FILTER, *(place.front for place in self.yard.places), *(seat[:2] for seat in here.SEATS), *(bed[:2] for bed in here.BEDS)
        return ((basins.REACH, fronts), (basins.REACH, [(plant.x, plant.z) for plant in self.plants]), (basins.REACH, [spot.place for spot in self.spots]),
                (basins.RADIUS, self.pipes.steps), (2 * basins.REACH, [(basin.x, basin.z) for basin in self.terrain.basins]))

    def give_up(self, site):
        """Take back the order to build. What had been brought is left there, to be collected."""
        for agent in self.agents:
            if site in (getattr(agent.item, "site", None), getattr(agent.item, "target", None)):
                self.release(agent)
                agent.route, agent.state = None, "stuck"        # chooses again at the next tick
        self.yard.remove(site)
        for agent in self.agents:
            if agent.stock is site:
                self.release(agent)
                if agent.load:
                    self.leave_load(agent)
        for kind, kg in site.held.items():
            self.drop(kind, kg, *site.front)
        self.open_ground()
        self.reason = self.why()

    def leave_load(self, agent):
        """Bring a load somewhere else, or put it down when there is no room."""
        agent.stock = next((place for place in self.yard.stores if place.room >= agent.carried), None)
        for kind, kg in agent.load.items():
            if agent.stock:
                agent.stock.expect(kind, kg)
            else:
                self.drop(kind, kg, agent.x, agent.z)
        if not agent.stock:
            agent.load = {}
        agent.route, agent.state = None, "stuck"

    def drop(self, kind, kg, x, z):
        """Put things on the ground, in pieces one person can carry."""
        while kg:
            part, n = min(kg, CARRY), len(self.items)
            self.items.append(Item(n, kind, 0, x + .7 * math.sin(n * 2.4), z + .7 * math.cos(n * 2.4), n * 1.3, part, marked=True))
            kg -= part
        self.changes += 1

    def count_ruins(self):
        """Weigh what is left of the ruins. The ground is free where nothing is."""
        holding = [0] * len(here.RUINS)
        for item in self.items:
            if item.ruin is not None:
                holding[item.ruin] += item.kg
        gone = [n for n, kg in enumerate(holding) if not kg and self.holding[n]]
        self.holding = holding
        return gone

    @property
    def gone_ruins(self):
        """Numbers of those which do not stand there any more: taken apart, or driven away."""
        return [n for n, (kg, whole) in enumerate(zip(self.holding, self.whole)) if whole and not kg or n in self.machines.gone]

    def open_ground(self):
        """Let people walk where ruins were, and not where the water has risen nor through what is built."""
        self.paths.closed = frozenset(closed_cells(self.terrain, self.gone_ruins, self.barred))
        self.follow_relief()

    @property
    def barred(self):
        """(x, z, radius) of what stands there or is closed, besides the ruins and the camp."""
        return *self.yard.solid, *self.zones.solid

    def soak(self):
        """The rain, and what the basins lose in a tick. The ways change when somebody can no longer walk through one."""
        rain = raining(self.nature.seed, self.minutes)
        water = MINUTES_PER_TICK / LONG * self.weather.water
        if rain:
            self.watering.rain(BARREL * water)
        elif self.weather.dry:
            self.watering.parch((self.weather.lost - 1) * MINUTES_PER_TICK / 1440)
        change = CAUGHT * water if rain else -LOST * self.weather.lost * MINUTES_PER_TICK / 1440
        moved = [basin.pour(change) for basin in self.terrain.basins if basin.stage]
        if rain:
            waters = [self.receiver(sheet.x, sheet.z, sheet.turn) for sheet in self.yard.sheets]
            moved += [vessel.pour(SHED * water) for vessel in waters if vessel]
        moved.append(self.pipes.flow(MINUTES_PER_TICK / 60))
        for basin in self.terrain.basins:
            if abs(basin.level - basin.seen) > .1:
                basin.seen = basin.level
                self.nature.freshen(basin)
        if any(moved) and frozenset(closed_cells(self.terrain, self.gone_ruins, self.barred)) != self.paths.closed:
            self.open_ground()

    @property
    def rain(self):
        return raining(self.nature.seed, self.minutes)

    @property
    def storm(self):
        """Strength of the sandstorm, from 0 to 1."""
        return self.weather.storm

    @property
    def solids(self):
        """(x, z, radius) of all that stands on the map."""
        return *solids(self.gone_ruins), *self.yard.solid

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
        """Whether the fire of the camp is lit: around the meals, at night and for those who use it."""
        return not self.working or any(agent.state == "work" and getattr(agent.item, "by_fire", False) for agent in self.agents)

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
        self.weather.step(minutes)
        self.soak()
        if self.nature.step(minutes, self.barren if minutes % 1440 == DAWN else ()):
            self.open_ground()
        if self.lake.step(minutes, MINUTES_PER_TICK / 1440, self.weather.water if self.rain else 0):
            self.open_ground()
        if self.drinking.step(MINUTES_PER_TICK / 60):       # the drum is used again, not the rest
            inputs = RECIPES["filter"].inputs
            place = self.pipes.beside(*here.FILTER, 2.) or here.FILTER         # where somebody can pick it up
            self.drop("scrap_metal", inputs["scrap_metal"], *place)
            self.drop("inert_residue", sum(inputs.values()) - inputs["scrap_metal"], *place)
        for bed in self.yard.beds:
            bed.grow(self.terrain, MINUTES_PER_TICK / 1440)
        self.meals.step(minutes)
        if self.zones.step(minutes):
            self.open_ground()
        self.relief.step(minutes)
        self.soil.step(MINUTES_PER_TICK / 1440)
        if here.SLOPES:
            self.slopes.step(MINUTES_PER_TICK / 1440)
        nursery.step(self, MINUTES_PER_TICK / 1440)
        self.mountain.step(self, MINUTES_PER_TICK / 1440)
        self.ditches.step(MINUTES_PER_TICK / 1440, self.rain)
        for place in self.yard.places:
            if place.kind == "composter":
                place.step(self, MINUTES_PER_TICK / 1440)
            elif isinstance(place, Washer):
                place.step(self, MINUTES_PER_TICK / 60)
        days = MINUTES_PER_TICK / 1440
        self.river.step(self, days)
        self.cereals.step(days)
        self.stands.step(days)
        mill.step(self, MINUTES_PER_TICK / 60)
        self.contracts.step()
        self.trade.step(minutes)
        self.animals.step(minutes)
        self.grass.step(minutes)
        self.herds.step()
        self.forest.step()
        if here.HARSH:
            self.habitat.step()
        for agent in self.agents:
            agent.thirst = min(WORST, agent.thirst + NEED * MINUTES_PER_TICK / 1440)
            self.act(agent)
        self.machines.step()
        self.belts.step()
        self.industry.step()
        self.energy.step()
        self.arrivals.step(minutes)
        self.learned.step()
        self.reason = self.why()

    def act(self, agent):
        if agent.state in ("fetch", "walk") and not self.busy(agent) and not isinstance(agent.item, Drink):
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
            speed = (TOOLS[agent.tool][0] if agent.tool else HANDS) * (SLOWED if agent.thirst >= PARCHED or agent.hunger >= HUNGRY else 1) * self.weather.pace
            if isinstance(agent.item, (Sort, Craft)) and not agent.item.by_fire:
                speed *= ease(agent.item.site)
                saws = self.machines.sawmill
                if isinstance(agent.item, Craft) and agent.item.name == "board" and saws.powered:
                    speed *= saws.faster
                    saws.use(saws.digs)
                if agent.item.site.kind == "mechanic" and self.energy.stock >= SAWS * MINUTES_PER_TICK / 60:
                    speed *= FASTER
                    self.energy.use(SAWS * MINUTES_PER_TICK / 60)
            agent.done += speed * MINUTES_PER_TICK / 60
            if agent.done >= agent.item.kg:
                self.pick_up(agent)
        else:
            self.choose(agent)

    def arrive(self, agent):
        agent.route = None
        if agent.state == "fetch" and isinstance(agent.item, Haul):
            haul, agent.item = agent.item, None
            haul.source.take(haul.kind, haul.kg)
            agent.load, agent.stock = {haul.kind: haul.kg}, haul.target
            self.go(agent, "deliver", haul.target.front)
        elif agent.state == "fetch" and isinstance(agent.item, Water):
            agent.item.fill()
            self.go(agent, "walk", agent.item.place)
        elif agent.state == "fetch":
            agent.ready = True
            if isinstance(agent.item, Item) and agent.item.loose and self.barrows_left:
                agent.barrow = True
            self.go(agent, "walk", (agent.item.x, agent.item.z))
        elif agent.state == "walk":
            agent.state, agent.done = "work", 0.
            agent.heading = facing(agent.item) or agent.heading
        elif agent.state == "deliver":
            if agent.load:
                agent.stock.receive(agent.load)
            if agent.stock in (None, self.depot) and agent.tool:
                self.tools[agent.tool] = None
                agent.tool, agent.ready, agent.barrow = None, False, False
            agent.load, agent.stock = {}, None
            self.choose(agent)
        else:
            agent.state = "rest"
            agent.heading = agent.goal[2]

    def pick_up(self, agent):
        """The work on a piece is done: it is on the back, or only off its ruin."""
        item, agent.item = agent.item, None
        if isinstance(item, Spot):
            self.spots.remove(item)
            self.nature.plant(item.kind, item.x, item.z, Random(self.minutes * 7 + agent.id), wet=0.)
            self.choose(agent)
            return
        if isinstance(item, Chore):
            item.finish()
            self.record(item)
            if isinstance(item, Dig) and item.site.stage:
                self.nature.dig(item.site)
                self.drop("gravel", basins.STONES * item.kg // basins.EFFORT, *item.place)
            if isinstance(getattr(item, "site", None), removal.Removal) and item.site.built:
                removal.finish(self, item.site)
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

    def record(self, chore):
        if isinstance(chore, Sort):
            self.records["sorted"] += chore.kg
        elif isinstance(chore, Harvest):
            self.records["harvested"] += YIELD
        elif isinstance(chore, Craft):
            self.records.update(RECIPES[chore.name].outputs or {chore.name: 1})
            self.machines.kits += chore.name == "kit"

    def release(self, agent):
        """Give up the piece of waste in charge, which stays on the ground."""
        if agent.item:
            if isinstance(agent.item, Chore):
                agent.item.give_up()
            elif agent.item.loose:
                agent.stock.forget(agent.item.kind, agent.item.kg)
                if not agent.load:
                    agent.stock = None
            agent.item.agent = agent.item = None

    # --- decisions

    def choose(self, agent):
        """Next thing to do for somebody free, wherever they stand."""
        far = self.paths.far((agent.x, agent.z)) > LONG_WAY
        free = not agent.load and not agent.tool
        if not self.sleeping and not agent.load and (drink := self.drinking.to_drink(agent, far)):
            agent.item = drink
            drink.agent = agent.id
            self.go(agent, "walk", drink.place)
            return
        if self.busy(agent):
            found = self.best(agent) if agent.load else self.first_work(agent, free)
            chore = found and found[0]
            if isinstance(chore, Chore) and agent.tool and agent.tool not in self.able(chore):
                self.go(agent, "deliver", here.HOME)         # give the tool back first
                return
            if not found and free and (chore := self.yard.spare() or self.drinking.to_boil() or self.meals.to_cook() or self.pipes.to_pump(plants=False)):
                found = chore, None
            if found:
                agent.item, tool = found
                agent.item.agent = agent.id
                if isinstance(agent.item, Chore):
                    agent.item.begin()
                    if not tool:
                        water = isinstance(agent.item, Water)
                        self.go(agent, "fetch" if water or isinstance(agent.item, Haul) else "walk", agent.item.shore if water else agent.item.place)
                        return
                elif agent.item.loose:
                    agent.stock = agent.stock or self.yard.store(agent.item.kind, agent.item.kg, (agent.item.x, agent.item.z))
                    agent.stock.expect(agent.item.kind, agent.item.kg)
                if agent.tool is None:
                    agent.tool, self.tools[tool] = tool, agent.id
                if agent.ready:
                    self.go(agent, "walk", (agent.item.x, agent.item.z))
                else:
                    self.go(agent, "fetch", here.HOME)
                return
        if agent.tool or agent.load:
            self.go(agent, "deliver", agent.stock.front if agent.load else here.HOME)
            return
        place = self.arrivals.bed(agent.id) if self.sleeping else here.SEATS[agent.id]
        if agent.goal != place or agent.state != "rest":
            if math.dist((agent.x, agent.z), place[:2]) < .1:
                agent.goal, agent.state, agent.route, agent.heading = place, "rest", None, place[2]
            else:
                self.go(agent, "home", place)

    def first_work(self, agent, free):
        """(chore, tool or None) of what comes first in the order of the player, or None. `free`: without a tool."""
        near = self.paths.far((agent.x, agent.z)) < LONG_WAY      # somebody far away would keep the fire waiting for hours
        if near and (chore := self.drinking.low and self.drinking.to_boil() or self.meals.low and self.meals.to_cook()):
            return chore, None
        tools = self.tools_for(agent)
        for family in self.priorities.order_for(agent.id):
            if family == "waste":
                chore = self.forest.to_do(agent, tools)
                if not chore and (found := self.best(agent)):
                    return found
                if not chore:
                    continue
            elif family == "water":
                if (kinds := self.yard.short_for_filter) and (found := self.best(agent, kinds)):
                    return found
                chore = self.yard.to_filter() or self.yard.to_dig(tools) or free and (self.to_refill() or self.to_water(self.plants)) or self.pipes.to_lay() or self.pipes.to_pump(plants=True)
            elif family == "food":
                chore = self.yard.raise_sites(self.yard.sites_of_gardens, tools) or free and (self.yard.to_tend() or self.cereals.to_do() or self.to_water(self.yard.beds) or self.herds.to_do() or nursery.to_pot(self))
            elif family == "sites":
                chore = self.yard.urgent(tools) or free and self.belts.to_fit()
            else:
                chore = self.on_grounds(agent)
            if chore:
                return chore, self.able(chore)[0] if chore.tool_for else None
        return None

    def to_refill(self):
        """Water to bring to the barrels, or None."""
        walk = self.watering.to_refill()
        return Refill(self.watering, *walk) if walk else None

    def to_water(self, growing):
        """A bucket to bring to some of what grows, or None."""
        walk = self.watering.next(self.pipes.taps, SPRAY, growing)
        return Water(self.watering, *walk) if walk else None

    def on_grounds(self, agent):
        """Something to do for the machines, then on the road, on the terrace or around the lake, or None: the grounds would keep everybody for weeks."""
        tools = self.tools_for(agent)
        if not agent.tool and (drive := self.machines.to_haul(agent)):       # a loaded lorry does the work of ten people
            return drive
        return self.machines.to_do(agent, tools) or next(filter(None, (ground.next(self, tools) for ground in self.grounds)), None)

    def tools_for(self, agent):
        """The tools somebody can use now, the fastest first, and what for."""
        names = [agent.tool] if agent.tool else sorted((t for t, owner in self.tools.items() if owner is None and self.owns(t)), key=lambda t: -TOOLS[t][0])
        return {name: TOOLS[name][1] for name in names}

    def owns(self, tool):
        """Whether the camp has a tool: some must be made first."""
        return tool not in TO_MAKE or self.yard.count(tool) > 0

    def able(self, chore):
        """The tools for a chore, those nobody has first."""
        return sorted((t for t, (_, tasks) in TOOLS.items() if chore.tool_for in tasks and self.owns(t)), key=lambda t: (self.tools[t] is not None, -TOOLS[t][0]))

    def best(self, agent, kinds=None):
        """The nearest marked waste, piece of a ruin or place to plant this person can take now, with the tool for it. `kinds`: only these ones."""
        tools, rooms = self.tools_for(agent), {}
        at_home = self.paths.far((agent.x, agent.z)) < LONG_WAY
        found, nearest = None, NEARBY if agent.load else math.inf
        for item in chain(self.items, self.spots):
            if not item.marked or item.agent is not None or kinds and (item.kind not in kinds or not item.loose):
                continue
            if item.loose:
                if item.kind not in rooms:
                    rooms[item.kind] = min(agent.limit - agent.carried, self.room(item.kind, agent.stock))
                if item.kg > rooms[item.kind]:
                    continue
            tool = next((t for t in tools if item.task in TOOLS[t][1]), None)
            if tool is None or self.paths.far((item.x, item.z)) == math.inf:
                continue
            away = math.dist((item.x, item.z), (agent.x, agent.z))
            if away < nearest and self.back_in_time(item, self.paths.far((item.x, item.z)) if at_home else away):
                found, nearest = (item, tool), away
        return found

    def room(self, kind, stock=None):
        """Most kg of a kind which can be left somewhere, or in this stock."""
        return stock.room_for(kind) if stock else max(room for _, room in self.yard.rooms(kind))

    def go(self, agent, state, place):
        """Leave for a place. Without a way there, the relief being what it is, the person stays."""
        route = self.paths.route((agent.x, agent.z), place[:2])
        agent.goal = place
        if route:
            route.short = ARM if state == "walk" and (not isinstance(agent.item, Chore) or isinstance(agent.item, Water)) else 0.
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
        if self.drinking.cask < PARCHED and any(agent.thirst >= PARCHED for agent in self.agents):
            return "parched"
        if self.meals.portions < 1 and any(agent.hunger >= HUNGRY for agent in self.agents):
            return "hungry"
        if self.drinking.short(len(self.agents)):
            return "thirsty_soon"
        if self.meals.short:
            return "help_comes" if self.relief.coming else "hungry_soon"
        if lacking := self.machines.waits:
            return lacking
        waiting = [item for item in chain(self.items, self.spots) if item.marked and item.agent is None]
        if not waiting:
            return "wanting" if self.yard.wanting else None
        if not self.working:
            return "after_hours"
        reached = [item for item in waiting if self.paths.far((item.x, item.z)) < math.inf]
        if not reached:
            return "no_way"
        if all(item.loose for item in reached) and all(item.kg > self.room(item.kind) for item in reached):
            return "full"
        if not any(self.back_in_time(item, self.paths.far((item.x, item.z))) for item in reached):
            return "too_late"
        return "wanting" if self.yard.wanting else None

    # --- figures

    @property
    def depot(self):
        return self.yard.depot

    @property
    def barrows_left(self):
        """Wheelbarrows nobody uses."""
        return self.yard.barrows - sum(agent.barrow for agent in self.agents)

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
