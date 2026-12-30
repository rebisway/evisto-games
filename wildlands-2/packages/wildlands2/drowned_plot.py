"""What makes the fourth campaign: world, missions, sea, vessels, scenes and texts."""

import math

from . import drowned_scenes
from .drowned import ISLE, Drowned, Relief
from .drowned_items import JOURNAL
from .drowned_models import MODELS
from .drowned_missions import extension, missions
from .drowned_shader import DROWNED_SHADER
from .expedition import Belt, Gear
from .models import CATALOG
from .voxels import GROUND
from .voyage import Helm, Scenery, Vessels, Voyage

CATALOG.update(MODELS)


class Kit(Belt):
    """Tools made at the first port, then the lamp."""

    slots = (("7", "axe", "hatchet", "Hatchet"), ("8", "pick", "hammer", "Hammer"), ("9", "torch", "lamp", "Lamp"))

    def stock(self, session):
        items, world = session.world.inventory, session.campaign
        return {"axe": ("hatchet", items.get("hatchet", 0)), "pick": ("hammer", items.get("hammer", 0)),
                "torch": ("lamp", max(0, self.LAMPS-len(world.torches)))}


class DrownedPlot(Gear):
    title = "The Drowned Lands"
    save_key = "wildlands2_drowned_world"
    background = "#7fa9bd"
    shader = DROWNED_SHADER
    journal = JOURNAL
    session, controls, terrain, vehicles = Voyage, Helm, Relief, Vessels
    spawn = (ISLE[0]+.5, GROUND+1., ISLE[1]+10.5)
    heading = math.pi/2
    world, scenery, belt = Drowned, Scenery, Kit
    flyer, desert = "drone", .1
    missions = staticmethod(missions)
    extension = staticmethod(extension)
    extras = staticmethod(drowned_scenes.extras)
    play = staticmethod(drowned_scenes.play)
    air = staticmethod(drowned_scenes.air)

    @staticmethod
    def climate(story):
        """Share of the way down of the sea."""
        return .985 if story.over else 0.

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
