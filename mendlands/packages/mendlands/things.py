"""Drawing of what the game counts: waste, camp and inhabitants."""
from array import array
import math

from . import models_camp, models_garden, models_landfill, models_market, models_vale, models_waste, models_yard
from .animals_view import AnimalsView
from .forest_view import ForestView
from .basins import RADIUS
from .belt_view import BeltView
from .ground_view import GroundView
from .hoist_view import HoistView
from .lake_view import LakeView
from .land import here
from .light import corner_light
from .machine_view import MachineView
from .machines import Drive
from .mountain_view import MountainView
from .people import draw_person
from .pipe_view import PipeView
from .place_view import PlaceView
from .reserve import RADIUS as ROCK_WIDE
from .ruin_view import RuinView
from .scars_view import ScarsView
from .shadows import SHADOW, ground_color, lean, lean_to_end, patch, shadow_place
from .shader_fire import MIDDLE
from .shapes import THING, lowest, ring, simpler
from .turns import pitch, product, yaw
from .vale_view import ValeView

LIGHTS = 4
FLAGS = 16          # around the rock which is protected
FLAME = "#334040FF"  # colour which tells the shader to draw the fire
FACING = 1.5        # turn of the tap of the cask, away from the fire
# metres from the eye where a simpler model is enough, and the smallest part it keeps: less than a pixel
SIMPLER = ((90., .05), (220., .12))
REACH = 6.          # metres around the place of a thing which hold all of it and its shadow
WASTE = {"mixed_waste": (models_waste.sack, models_waste.cartons), "scrap_wood": (models_waste.planks, models_waste.pallet),
         "scrap_metal": (models_waste.sheets, models_waste.iron), "gravel": (models_yard.gravel,), "organic_waste": (models_yard.organic,), "compost": (models_landfill.compost,),
         "scrap_glass": (models_yard.glass_crate,), "scrap_plastic": (models_yard.plastic,), "scrap_rubber": (models_yard.tyres,), "inert_residue": (models_yard.residue,), "board": (models_yard.board,), "sand": (models_yard.sand,), "charcoal": (models_yard.charcoal,), "vegetables": (models_garden.vegetables,),
         "soiled_earth": (models_market.soiled_earth,), "grain": (models_vale.grain,), "flour": (models_vale.flour,), "bread": (models_vale.bread,)}
# height and width in metres of a piece of each kind in the depot
PILES = {"mixed_waste": (.34, .62), "scrap_wood": (.17, .55), "scrap_metal": (.12, .55)}


def finest(away):
    """Smallest part worth drawing at this distance."""
    return max((size for start, size in SIMPLER if away > start), default=0.)


def in_picture(group, sees):
    """The same draw with only the copies which may be in the picture, None when there are none."""
    draw, what = group
    places = draw.get("transforms")
    if places is None:
        return group
    kept = [n for n in range(len(places) // 8) if sees(*places[8 * n:8 * n + 3], REACH)]
    if 8 * len(kept) == len(places):
        return group
    if not kept:
        return None
    fewer = array("f")
    for n in kept:
        fewer.extend(places[8 * n:8 * n + 8])
    return {**draw, "transforms": fewer}, what and (what[0], [what[1][n] for n in kept])


class Things:
    def __init__(self):
        self.meshes = {}
        self.waste, self.seen = [], None    # draws of the waste, and the state they show
        self.places, self.laid = {}, None   # of each item on the ground, and the ground they lie on
        self.stands, self.held = [], None   # the same for the camp
        self.shades, self.shaded = {}, None # of each shadow, and the ground and brush they show
        self.ruins, self.places_built, self.pipes = RuinView(), PlaceView(), PipeView()
        self.grounds, self.animals, self.felling = GroundView(), AnimalsView(), ForestView()
        self.belts, self.mountain = BeltView(), MountainView()
        self.vale, self.scars = ValeView(), ScarsView()
        self.lake, self.machine, self.hoist = LakeView(), MachineView(), HoistView()
        self.laying = []                    # points of the pipe in the hand
        self.planned = None                 # a place in the hand, and whether it can stand there
        self.busy = False                   # a simpler model was made for this frame
        self.time = 0.
        self.brush = 0

    def forget(self):
        """Another world begins: only the meshes are still good."""
        self.pipes.forget()
        self.seen = self.held = self.laid = self.shaded = None
        self.ruins.forget()
        self.places_built.forget()
        self.grounds.forget()
        self.lake.forget()
        self.vale.forget()
        self.scars.forget()
        self.animals.forget()

    def mesh(self, ui, name, make, *values):
        if name not in self.meshes:
            made = make(*values)
            self.meshes[name] = ui.mesh_upload(made if isinstance(made, array) else made.vertices)
        return self.meshes[name]

    def far_mesh(self, ui, name, make, away, share=1.):
        """Mesh of a model as fine as its distance asks, or of the lowest `share` of its parts.
        One simpler model at most is made in a frame."""
        size = finest(away)
        key = f"{name} {size}" if size else name
        if key not in self.meshes:
            if self.busy and name in self.meshes:
                return self.meshes[name]
            self.busy = True
            # a model made of small parts only keeps those it can
            self.meshes[key] = ui.mesh_upload(lowest(simpler(make, size), share) or lowest(simpler(make, size / 2), share) or lowest(make(), share))
        return self.meshes[key]

    def draws(self, ui, world, camera, chosen, dt, brush=0, visit=None, film=None):
        """[(element of scene3d, what its copies are)]: ("item", numbers), ("agent", numbers) or None."""
        self.time += 0 if world.clock.paused else dt
        self.brush, self.busy = brush, False
        town, terrain = world.settlement, world.terrain
        sees, eye = camera.sight(), camera.eye
        found = []
        for group in self.debris(ui, town, terrain) + self.camp(ui, town, terrain, eye) + self.places_built.draws(self, ui, town) + self.pipes.draws(self, ui, town, self.laying) + self.grounds.draws(self, ui, town) + self.belts.draws(self, ui, town) + self.mountain.draws(self, ui, town) + self.lake.draws(self, ui, town) + self.vale.draws(self, ui, town, 0 if world.clock.paused else dt) + self.scars.draws(self, ui, town):
            if seen := in_picture(group, sees):
                found += self.by_distance(ui, seen, eye)
        if self.planned:
            found += self.by_distance(ui, self.places_built.planned(terrain, *self.planned), eye)
        found += self.ruins.visible(self, ui, town, camera, sees)
        found += self.animals.draws(self, ui, town, eye, sees) + self.felling.draws(self, ui, town, eye, sees)
        part = min(1., world.clock.pending_ticks)
        found += [(draw, None) for draw in self.lake.waters(ui, town, eye, sees, self.time, part)]
        found += self.machine.draws(self, ui, town, eye, sees, part) + self.hoist.draws(self, ui, town, sees)
        driving = [agent for agent in town.agents if agent.state == "work" and isinstance(agent.item, Drive)]
        people = [(agent, *agent.place(part)) for agent in town.agents if not town.arrivals.indoors(agent) and agent not in driving]
        for driver in driving:
            at, heading = self.machine.seat(terrain, driver.item.engine, part)
            found += draw_person(self, ui, town, driver, at, heading, part, math.dist(at, eye), False)
        somebody = visit.person(town) if visit and visit.view else None
        if somebody and visit.followed is None:
            people.append((somebody, somebody.x, somebody.z, somebody.heading))
        for person, x, z, heading in people:
            at = x, terrain.height(x, z), z
            followed = person is somebody
            found += draw_person(self, ui, town, person, at, heading, part, math.dist(at, eye),
                                 chosen == ("agent", person.id) and not followed, followed and visit.view == "eyes")
        for caller, place in ((town.trade.visitor, town.trade.market), (town.relief.visitor, town.depot), (town.zones.team, town.depot)):
            if caller.here and sees(caller.x, terrain.height(caller.x, caller.z), caller.z, 3):
                x, z, heading = caller.place(part)
                at, number = (x, terrain.height(x, z), z), town.yard.places.index(place)
                found += [(draw, what and ("place", [number])) for draw, what in draw_person(self, ui, town, caller, at, heading, part, math.dist(at, eye), False)]
        if film and film.truck:
            found += self.machine.lorry(self, ui, terrain, *film.truck)
            for person, x, z, heading in film.people():
                found += draw_person(self, ui, town, person, (x, terrain.ground(x, z), z), heading, part, 0., False)
        for spot in town.spots:
            at = spot.x, terrain.height(spot.x, spot.z), spot.z
            if sees(*at, 2):
                found.append((self.mark(ui, at, .45), None))
        for basin in terrain.basins:
            if not basin.stage and sees(basin.x, terrain.height(basin.x, basin.z), basin.z, 5):
                height = max(terrain.height(*basin.at(a, b)) for a, b in ((0, 4), (4, 0), (0, -4), (-4, 0)))
                found.append((self.wide_mark(ui, (basin.x, height, basin.z), RADIUS), None))
        if town.reserve.at:             # little flags around the rock which is protected
            found += self.flags(ui, terrain, town.reserve.at, eye, sees)
        if chosen and chosen[0] == "place":
            place = town.yard.places[chosen[1]]
            found.append((self.wide_mark(ui, (place.x, max(terrain.height(*point) for point in place.corners), place.z), 1.3 * max(place.plan.half)), None))
        if chosen and chosen[0] == "item" and not town.items[chosen[1]].gone:
            item = town.items[chosen[1]]
            found.append((self.mark(ui, (item.x, terrain.height(item.x, item.z), item.z), 1.1), None))
        return found

    def by_distance(self, ui, group, eye):
        """The copies of a model shared between its finer and simpler meshes."""
        draw, what = group
        make = draw.get("model")
        if not make:
            return [group]
        draw = {key: value for key, value in draw.items() if key not in ("model", "name", "share")}
        name, share = group[0].get("name", make.__name__), group[0].get("share", 1.)
        places, shares = draw["transforms"], {}
        for n in range(len(places) // 8):
            shares.setdefault(finest(math.dist(places[8 * n:8 * n + 3], eye)), []).append(n)
        found = []
        for size, copies in shares.items():
            some = array("f")
            for n in copies:
                some.extend(places[8 * n:8 * n + 8])
            away = max((start + 1 for start, smallest in SIMPLER if smallest == size), default=0.)
            found.append(({**draw, "mesh": self.far_mesh(ui, name, make, away, share), "transforms": some},
                          what and (what[0], [what[1][n] for n in copies])))
        return found

    def flags(self, ui, terrain, middle, eye, sees):
        places = array("f")
        for n in range(FLAGS):
            x, z = middle[0] + ROCK_WIDE * math.sin(n * math.tau / FLAGS), middle[1] + ROCK_WIDE * math.cos(n * math.tau / FLAGS)
            if terrain.cell(x, z):
                places.extend((x, terrain.height(x, z), z, 3.2, 0., 0., 0., 1.))
        group = in_picture(({"model": models_market.flag_rock, "transforms": places, "color": THING, "params": (1, 0, 0, 0), "pick": False}, None), sees)
        return self.by_distance(ui, group, eye) if group else []

    def mark(self, ui, at, size):
        return {"mesh": self.mesh(ui, "ring", ring), "at": (at[0], at[1] + .12, at[2]), "scale": size,
                "color": THING, "params": (1, 2, 0, 0), "pick": False}

    def wide_mark(self, ui, at, size):
        """The same around something large, with a thinner line."""
        return {**self.mark(ui, at, size), "mesh": self.mesh(ui, "wide_ring", ring, .97)}

    def light(self, terrain, x, z):
        size = terrain.cell_m
        sun, sky = corner_light(terrain, round(x / size), round(z / size))
        return .8 * sun + .2 * sky

    def shadow(self, ui, terrain, at, name):
        """Shadow of a single thing."""
        return {"mesh": self.mesh(ui, "shadow_" + name, patch, name), "color": ground_color(terrain, at[0], at[2], self.brush),
                "transforms": array("f", shadow_place(terrain, at[0], at[2], turn=lean_to_end(terrain, at[0], at[2], name))), "params": SHADOW, "pick": False}

    def shade(self, terrain, x, z):
        """Colour and place of a shadow, kept as long as the ground is the same."""
        ground = terrain.version, self.brush
        if self.shaded != ground:
            self.shaded = ground
            self.shades.clear()
        if (x, z) not in self.shades:
            self.shades[x, z] = ground_color(terrain, x, z, self.brush), shadow_place(terrain, x, z)
        return self.shades[x, z]

    def shadows(self, ui, terrain, casters):
        """Shadows of many things, (name, x, z, scale), those of a same kind on a same ground together."""
        groups = {}
        for name, x, z, scale in casters:
            color, place = self.shade(terrain, x, z)
            groups.setdefault((name, color), array("f")).extend((*place[:3], scale, *place[4:]))
        return [({"mesh": self.mesh(ui, "shadow_" + name, patch, name), "color": color, "transforms": places,
                  "params": SHADOW, "pick": False}, None) for (name, color), places in groups.items()]

    def debris(self, ui, town, terrain):
        state = town.changes, terrain.version, self.brush
        if self.seen != state:
            self.seen = state
            groups, casters = {}, []
            for item in town.items:
                if item.loose:
                    make = WASTE[item.kind][item.look]
                    place, shade = self.lay(terrain, item)
                    places, numbers = groups.setdefault((make, shade, item.marked), (array("f"), []))
                    places.extend(place)
                    numbers.append(item.id)
                    casters.append((make.__name__, item.x, item.z, place[3]))
            self.waste = [({"model": make, "transforms": places, "color": THING,
                            "params": ((shade + .5) / LIGHTS, .55 * marked, 0, 0)}, ("item", numbers))
                          for (make, shade, marked), (places, numbers) in groups.items()] + self.shadows(ui, terrain, casters)
        return self.waste

    def lay(self, terrain, item):
        """The 8 numbers of an item on the ground, and its light."""
        if self.laid != terrain.version:
            self.laid = terrain.version
            self.places.clear()
        key = item.id, item.kg
        if key not in self.places:
            x, z = item.x, item.z
            self.places[key] = ((x, terrain.height(x, z) - .02, z, .75 + .05 * item.kg, *product(lean(terrain, x, z), yaw(item.turn))),
                                min(LIGHTS - 1, int(self.light(terrain, x, z) * LIGHTS)))
        return self.places[key]

    def camp(self, ui, town, terrain, eye):
        filters = town.drinking.media > 0
        state = dict(town.depot.held), town.barrows_left, filters, terrain.version, self.brush
        if self.held != state:
            self.held = state
            stands = [(models_camp.hut, *here.HUT), (models_camp.depot, *here.DEPOT, 0.), (models_camp.fireplace, *here.FIRE, 0.),
                      (models_camp.rack, *here.RACK), (models_camp.water, *here.WATER), *((models_camp.tent, *tent) for tent in here.TENTS),
                      (models_camp.cask, *here.CASK, FACING), *(((models_camp.filter_drum, *here.FILTER, .4), (models_camp.cauldron, *here.FIRE, 0.)) if filters else ()),
                      *((models_yard.wheelbarrow, *place) for place in here.BARROWS[:town.barrows_left])]
            groups = {}
            for make, x, z, turn in stands:
                groups.setdefault(make, array("f")).extend((x, terrain.height(x, z), z, 1., *yaw(turn)))
            self.fill_depot(town.depot, terrain.height(*here.DEPOT) + .17, groups)
            stored = {models_camp.depot, *(looks[0] for looks in WASTE.values())}
            self.stands = [({"model": make, "transforms": places, "color": THING,
                             "params": (1, 0, 0, 0), "pick": make in stored},
                            ("place", [0] * (len(places) // 8)) if make in stored else None) for make, places in groups.items()]
            self.stands += self.shadows(ui, terrain, [(make.__name__, x, z, 1.) for make, x, z, _ in stands]
                                       + [("log", x, z, 1.) for x, z, *_ in here.LOGS])
        found = list(self.stands)
        if town.fire:
            foot = here.FIRE[0], terrain.height(*here.FIRE), here.FIRE[1]
            x, y, z = away = [a - b for a, b in zip(eye, foot)]
            turn = product(yaw(math.atan2(x, z)), pitch(-math.atan2(y - MIDDLE, math.hypot(x, z))))
            found.append(({"mesh": self.mesh(ui, "flame", models_camp.flame), "transforms": array("f", (foot[0], foot[1] + MIDDLE, foot[2], 1., *turn)),
                           "color": FLAME, "params": (*away, 1), "blend": True, "pick": False, "shadow": False}, None))
        return found

    @staticmethod
    def fill_depot(depot, floor, groups):
        """What the depot holds, a piece for each 10 kg started, one platform for each kind."""
        for column, (kind, (high, wide)) in enumerate(PILES.items()):
            for n in range(math.ceil(depot.held.get(kind, 0) / 10)):
                layer, row, side = n // 6, n % 6 // 2, n % 2
                turn = .35 * (n * 7 % 5 - 2) if kind == "mixed_waste" else math.pi / 2 + .06 * (n * 7 % 5 - 2)
                groups.setdefault(WASTE[kind][0], array("f")).extend(
                    (here.DEPOT[0] - 2 + 2 * column + (side - .5) * wide * 1.3, floor + high * layer, here.DEPOT[1] - .75 + .75 * row, .8, *yaw(turn)))
