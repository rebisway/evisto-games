"""The missions for the player: their window, the goal shown on the bar, and the hints which come when nothing goes on."""
from importlib import import_module
import textwrap

from .hoist_window import VIEW
from .land import here
from .removal import EQUIPMENT
from .toolbar import EDGE, GOOD, PALE, SHORT, TEXT
from .town_panel import BASIN, LAKE, PIPE, ROAD, ROCK, SOIL
from .window import MARGIN, WIDE, Window

STUCK = 120.            # seconds without any progress before a hint
NEWS = 12.              # seconds during which a mission is said to be done
WALLS = 142., 222.          # rock of the quarry which is easy to see, not far from the road
LINE = 74               # letters in a line of hint


def amount(tr, goal, value):
    """Rounded down, so that a goal never looks reached before it is."""
    return tr("of_" + goal.unit, int(10 * value) / 10 if goal.unit in ("m3", "days") else int(value), goal.target)


class Guide:
    """What the player is told, in real time."""

    def __init__(self):
        self.seen, self.still, self.told = None, 0., 0.
        self.news = None        # what has just happened: its text, then the name of another text or those of people
        self.asked = False      # the player wants the hint at once

    def watch(self, missions, town, dt):
        """Follow the game. Whether there is some news."""
        goal = missions.goal
        seen = goal and (goal.name, missions.progress(goal))
        if seen != self.seen:
            if not (seen and self.seen and seen[0] == self.seen[0]):
                self.asked = False
            self.seen, self.still = seen, 0.
        self.still += dt
        self.told = max(0., self.told - dt)
        before = self.news
        if missions.news:
            self.news, missions.news, self.told = ("mission_done", "mission_" + missions.news.name), None, NEWS
        elif town.weather.news:
            self.news, town.weather.news, self.told = town.weather.news, None, NEWS
        elif town.relief.news:
            self.news, town.relief.news, self.told = town.relief.news, None, NEWS
        elif town.arrivals.news:
            self.news, town.arrivals.news, self.told = ("arrived", town.arrivals.news), (), NEWS
        elif town.animals.news:
            self.news, town.animals.news, self.told = ("animals_came", town.animals.news), None, NEWS
        elif town.grass.news:
            self.news, town.grass.news, self.told = town.grass.news, None, NEWS
        elif town.herds.news:
            self.news, town.herds.news, self.told = town.herds.news, None, NEWS
        elif town.lake.news:
            self.news, town.lake.news, self.told = (town.lake.news, 0), None, NEWS
        elif town.machines.news:
            self.news, town.machines.news, self.told = town.machines.news, None, NEWS
        elif town.habitat.news:
            self.news, town.habitat.news, self.told = town.habitat.news, None, NEWS
        elif town.zones.news:
            self.news, town.zones.news, self.told = town.zones.news, None, NEWS
        elif town.ditches.news:
            self.news, town.ditches.news, self.told = town.ditches.news, None, NEWS
        elif town.hoist.news:
            self.news, town.hoist.news, self.told = town.hoist.news, None, NEWS
        elif town.contracts.news:
            self.news, town.contracts.news, self.told = town.contracts.news, None, NEWS
        elif town.trade.news is not None:
            self.news, town.trade.news, self.told = ("traded", (str(town.trade.news),)), None, NEWS
        elif town.learned.news:
            self.news, town.learned.news, self.told = ("now_known", "know_" + town.learned.news), None, NEWS
        return self.news is not before

    @property
    def hinting(self):
        return self.asked or self.still > STUCK

    def line(self, tr, missions):
        """(text, colour) of the goal on the bar."""
        if self.told:
            key, what = self.news
            return tr(key, what if isinstance(what, int) else tr(what) if isinstance(what, str) else ", ".join(what)), GOOD
        goal = missions.goal
        if not goal:
            return tr("all_done"), GOOD
        return tr("goal_now", missions.all.index(missions.current) + 1, tr("goal_" + goal.name), amount(tr, goal, missions.progress(goal))), EDGE


class MissionsWindow(Window):
    title, key = "missions", "M"

    def __init__(self):
        super().__init__()
        self.chosen = None      # the mission the player looks at, else the current one

    def fill(self, tr, game, missions):
        current = missions.current
        shown = self.chosen or current or missions.all[-1]
        y = self.heading(f"{missions.all.index(shown) + 1}. {tr('mission_' + shown.name)}", 58, "" if missions.is_done(shown) or not shown.goals else tr("any_order"))
        for goal in shown.goals:
            y = self.goal(tr, missions, goal, y)
        for name in shown.later:
            self.text(tr("not_yet", tr("later_" + name)), MARGIN, y + 10, PALE, .8)
            y += 22
        if shown is current:
            y = self.hint(tr, game, missions.goal, y + 6)
        y = self.heading(tr("all_missions"), y + 8, tr("missions_done", missions.done, missions.count))
        for number, mission in enumerate(missions.all, 1):
            self.row(tr, missions, number, mission, y, mission is shown)
            y += 27

    def goal(self, tr, missions, goal, y):
        """A goal with a bar which fills."""
        value, reached = missions.progress(goal), goal.name in missions.reached
        color, wide = GOOD if reached else TEXT, WIDE - 2 * MARGIN
        self.text(tr("goal_" + goal.name), MARGIN, y + 10, color, .9)
        self.text(amount(tr, goal, value), WIDE - MARGIN, y + 10, color, .85, "left")
        self.box(MARGIN, y + 22, wide, 6, "#11171A")
        if value:
            self.box(MARGIN, y + 22, wide * value / goal.target, 6, GOOD if reached else EDGE)
        return y + 38

    def hint(self, tr, game, goal, y):
        """The hint once it is due or asked, and the button which shows where to begin."""
        if not game.guide.hinting:
            if self.words(tr("ask_hint"), MARGIN, y):
                game.guide.asked = True
            return y + 34
        for line in textwrap.wrap(tr("hint_" + goal.name), LINE):
            self.text(line, MARGIN, y + 10, SHORT, .82)
            y += 20
        if self.words(tr("show_me"), MARGIN, y + 4):
            show(game, goal.name)
        return y + 38

    def row(self, tr, missions, number, mission, y, shown):
        finished = missions.is_done(mission)
        over = self.over(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, 25)
        if over or shown:
            self.box(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, 25, "#3D4B53" if over else "#2C363C")
        color = GOOD if finished else TEXT if mission.goals else PALE
        self.text(f"{number}. {tr('mission_' + mission.name)}", MARGIN, y + 12, color, .88)
        count = sum(goal.name in missions.reached for goal in mission.goals)
        state = tr("done_so_far" if mission.later else "done") if finished else f"{count} / {len(mission.goals)}" if mission.goals else tr("to_come")
        self.text(state, WIDE - MARGIN, y + 12, color, .8, "left")
        if over and self.clicked:
            self.chosen = None if mission is missions.current else mission


def show_engine(game, engine, number):
    game.look_at(engine.x, engine.z)
    game.chosen = ("machine", number) if engine.works else ("ruin", engine.number)


def show(game, name):
    """Bring the player where a goal begins, with what it takes in the hand."""
    town = game.world.settlement
    game.clear()
    if here.name != "quarry" and import_module(f".story_{here.name}", __package__).show(game, name):
        return
    shops, areas = town.yard.workshops, [place for place in town.yard.places if place.built and place.kind == "sorting"]
    if name in ("cleared", "waste"):
        waste = min((item for item in town.items if item.loose and not item.marked), key=lambda item: town.paths.far((item.x, item.z)), default=None)
        if waste:
            game.collecting = True
            game.look_at(waste.x, waste.z)
    elif name == "pump" and (town.machines.kits or not shops):
        show_engine(game, town.machines.pump, 0)
    elif name in ("boards", "wheelbarrow", "pump") and shops:
        game.look_at(shops[0].x, shops[0].z)
        game.open(shops[0])
    elif name == "sorted" and areas:
        game.look_at(areas[0].x, areas[0].z)
        game.open(areas[0])
    elif name in ("beds", "newcomers"):
        shelters = town.arrivals.shelters if name == "newcomers" else ()
        if shelters:
            game.look_at(shelters[0].x, shelters[0].z)
            game.open(shelters[0])
        else:
            game.placing = "shelter"
            game.look_at(*here.HOME)
    elif name in ("garden", "harvest"):
        gardens = town.yard.gardens if name == "harvest" else ()
        if gardens:
            game.look_at(gardens[0].x, gardens[0].z)
            game.chosen = "place", town.yard.places.index(gardens[0])
        else:
            game.placing = "garden"
            game.look_at(*here.HOME)
    elif name in ("hollow", "brought"):
        game.placing = BASIN if name == "hollow" else PIPE
        game.look_at(*here.WATER[:2])
    elif name in ("road_cleared", "road_firm"):
        number = next((n for n in range(len(here.ROAD_PIECES)) if n not in town.road.cleared), 0) if name == "road_cleared" else here.ROAD_SOFT[0]
        game.look_at(*here.ROAD_PIECES[number][:2])
        game.placing = ROAD
    elif name in ("market", "exchange", "treated"):
        if town.trade.market:
            game.look_at(town.trade.market.x, town.trade.market.z)
            game.open(town.trade.market)
        else:
            game.placing = "market"
            game.look_at(*here.HOME)
    elif name in ("spring", "outlet", "shores", "water_clean"):
        game.placing = "filter_bed" if name == "water_clean" and town.lake.held >= 400 else LAKE
        game.look_at(*(here.SPRING if name == "spring" else here.OUTLET_WAY[0] if name == "outlet" else here.POND))
    elif name in ("machine", "rubble"):
        digger = town.machines.excavator
        by_digger = digger.works and not town.machines.works
        show_engine(game, digger if by_digger else town.machines, int(by_digger))
    elif name == "rocks":
        game.placing = ROCK
        game.look_at(*(town.reserve.at or WALLS))
    elif name == "garage":
        game.placing = "garage"
        game.look_at(*here.HOME)
    elif name == "tank":
        game.chosen = "tank", 0
        game.stand(*VIEW)
    elif name in ("water_found", "water_kept"):
        game.look_at(*here.POND)
    elif name == "needs":
        game.placing = "garden"
        game.look_at(*here.HOME)
    elif name == "tidy":
        place = next((place for place in town.yard.places if place.built and place.kind in EQUIPMENT), None)
        if place:
            game.look_at(place.x, place.z)
            game.open(place)
    elif name in ("surveyed", "removed", "healthy"):
        game.placing = SOIL
        game.look_at(*here.SOILED)
    elif name in ("meadow", "wood", "animals"):
        seeds = town.nature.seeds
        game.planting = next((kind for kind in seeds if seeds[kind]), None)
        game.look_at(*here.POND)
    else:
        game.placing = "sorting" if name in ("sorting", "sorted") else "craft_shop"
        game.look_at(*here.HOME)
