"""Taking down what the camp does not need any more: a site on the building itself, which gives back half of its materials."""
import math

from .improvements import IMPROVEMENTS, Works
from .land import here
from .places import Place, Plan
from .workshop import Workshop

BACK = .5               # part of the materials which are good again
PART = .4               # part of the effort of the building
EQUIPMENT = "storage", "sorting", "craft_shop", "market", "rain_sheet", "water_tower", "filter_bed", "solar", "battery", "composter"        # of the works, not of the life of the camp


class Removal(Place):
    def __init__(self, target, held=(), done=0):
        plan = Plan({}, max(1, round(PART * target.plan.effort)), 0, (), target.plan.front, target.plan.half)
        super().__init__("removal", target.x, target.z, target.turn, held, done, plan)
        self.target = target


def refusal(town, place):
    """Why a building cannot be taken down, or None."""
    if not place.built or place is town.depot or isinstance(place, (Works, Removal)) or any(math.dist((place.x, place.z), annex[:2]) < 1 for annex in here.ANNEXES.values()):
        return "not_removable"
    if town.works_on(place):
        return "being_improved"
    if place.kind == "shelter" and town.arrivals.beds - town.arrivals.sleepers(place) < len(town.agents):
        return "somebody_sleeps_there"
    if isinstance(place, Workshop) and len(town.yard.workshops) < 2:
        return "last_workshop"
    return None


def under_way(town, place):
    """The removal of a building which is ordered, or None."""
    return next((site for site in town.yard.sites if isinstance(site, Removal) and site.target is place), None)


def finish(town, site):
    """The building is gone. What it held and half of what it was made of lie there."""
    place, yard = site.target, town.yard
    for agent in town.agents:
        chore = agent.item
        if any(getattr(chore, name, None) in (site, place) for name in ("site", "target", "source", "pen")):
            town.release(agent)
            agent.route, agent.state = None, "stuck"        # chooses again at the next tick
    if place.kind == "pen":                 # its animals are free again
        town.herds.tame(place, None)
    works = [other for other in yard.places if isinstance(other, Works) and other.target is place]
    town.belts.forget(place)
    for gone in (site, *works, place):
        yard.remove(gone)
    for agent in town.agents:
        if agent.stock is place:
            town.leave_load(agent)
    if isinstance(place, Workshop):         # its tools go to another one
        yard.workshops[0].made.update(place.made)
    back = dict(place.held)
    for cost in (place.plan.cost, IMPROVEMENTS[place.kind].cost if place.improved else {}):
        for kind, kg in cost.items():
            back[kind] = back.get(kind, 0) + round(BACK * kg)
    for kind, kg in back.items():
        town.drop(kind, kg, place.x, place.z)
    town.records["taken_down"] += place.kind in EQUIPMENT
    town.open_ground()
