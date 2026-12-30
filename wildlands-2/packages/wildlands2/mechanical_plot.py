"""What makes the fifth campaign: world, missions, line of the trains, scenes and texts."""

import math

from . import mechanical_scenes
from .expedition import Belt, Gear
from .line import Line
from .mechanical import WORKSHOP, Mechanical, Works
from .mechanical_items import JOURNAL
from .mechanical_missions import extension, missions
from .mechanical_models import MODELS
from .mechanical_shader import MECHANICAL_SHADER
from .models import CATALOG
from .voxels import GROUND

CATALOG.update(MODELS)


class Tools(Belt):
    """Tools of the apprentice, then the lamp."""

    slots = (("7", "axe", "work hammer", "Hammer"), ("8", "pick", "wrench", "Wrench"), ("9", "torch", "lamp", "Lamp"))

    def stock(self, session):
        items, world = session.world.inventory, session.campaign
        return {"axe": ("work hammer", items.get("work hammer", 0)), "pick": ("wrench", items.get("wrench", 0)),
                "torch": ("lamp", max(0, self.LAMPS-len(world.torches)))}


class MechanicalPlot(Gear):
    title = "The Mechanical World"
    save_key = "wildlands2_mechanical_world"
    background = "#c9a86c"
    shader = MECHANICAL_SHADER
    journal = JOURNAL
    session = Line
    spawn = (WORKSHOP[0]+2.5, GROUND+1., WORKSHOP[1]+16.5)
    heading = math.pi
    world, scenery, belt = Mechanical, Works, Tools
    flyer, desert = "drone", .1
    missions = staticmethod(missions)
    extension = staticmethod(extension)
    extras = staticmethod(mechanical_scenes.extras)
    play = staticmethod(mechanical_scenes.play)
    air = staticmethod(mechanical_scenes.air)

    @staticmethod
    def climate(story):
        """Awakening of the land, from 0 to 1; it walks at the end."""
        return .99 if story.over else .04+.08*story.index

    @staticmethod
    def clouds(story, position):
        return 0

    @staticmethod
    def masked(story):
        return False

    @staticmethod
    def safe(session):
        return True

    @staticmethod
    def touch(session):
        return False
