"""What makes the third campaign: world, missions, light, scenes and texts."""

import math

from . import realms_scenes
from .models import CATALOG
from .expedition import Belt, Gear
from .realms import EARTH, GATE, SHADOW, SITES, Isles, Realms
from .realms_items import JOURNAL
from .realms_missions import extension, missions
from .realms_shader import REALMS_SHADER
from .realms_tree import world_tree
from .tasks import distance
from .voxels import GROUND

CATALOG["world tree"] = world_tree


class RealmBelt(Belt):
    """Tools made in the realm of earth, then the lantern."""

    slots = (("7", "axe", "maul", "Maul"), ("8", "pick", "stone pickaxe", "Pickaxe"), ("9", "torch", "lamp", "Lamp"))

    def stock(self, session):
        items, world = session.world.inventory, session.campaign
        return {"axe": ("maul", items.get("maul", 0)), "pick": ("stone pickaxe", items.get("stone pickaxe", 0)),
                "torch": ("lamp", max(0, self.LAMPS-len(world.torches)))}


class RealmsPlot(Gear):
    title = "The Ten Elemental Realms"
    save_key = "wildlands2_realms_world"
    background = "#1c3d48"
    shader = REALMS_SHADER
    journal = JOURNAL
    spawn = (EARTH[0]+.5, GROUND+1., EARTH[1]+22.5)
    heading = math.pi
    world, scenery, belt = Realms, Isles, RealmBelt
    flyer, desert = "glider", .1
    missions = staticmethod(missions)
    extension = staticmethod(extension)
    extras = staticmethod(realms_scenes.extras)
    play = staticmethod(realms_scenes.play)

    @staticmethod
    def climate(story):
        """Harmony of the world, from 0 to 1."""
        return .99 if story.over else .05+.09*story.index

    @staticmethod
    def clouds(story, position):
        """Dusk around the realm of shadow, softer once its essence is won."""
        away = math.hypot(position[0]-SHADOW[0], position[2]-SHADOW[1])
        return round((4 if story.index > 5 else 7)*max(0., min(1., (95-away)/50)))

    @staticmethod
    def masked(story):
        return False

    @staticmethod
    def safe(session):
        return True

    @staticmethod
    def touch(session):
        """Gate of a realm: it leads to the next realm reached so far, the current one first."""
        story, count = session.world, min(session.world.index, 9)+1
        gates = [(x+GATE[0], GROUND+1, z+GATE[1]) for x, z in SITES[:count]]
        here = next((index for index, gate in enumerate(gates) if distance(session.position, gate) < 2.4), None)
        if here is None or count < 2:
            return False
        goal = count-1 if here != count-1 else 0
        if here < count-1 and session.gate == here:
            goal = here+1
        x, y, z = gates[goal]
        session.gate = goal
        session.position = [x+.5, float(y), z+.5]
        story.message = "The gate leads to another realm."
        return True

    @staticmethod
    def air(brush, session):
        realms_scenes.air(brush, session)
