"""What makes the sixth campaign: world, missions, session, scenes and texts."""

import math
from array import array

from . import lighthouse_scenes
from .ascent import Ascent
from .expedition import Belt, Gear
from .finale import cuboid
from .lighthouse import FOREST, GATE, LANTERN, MINE, Nightland, REFUGE, Woods
from .lighthouse_items import JOURNAL
from .lighthouse_missions import extension, missions
from .lighthouse_models import MODELS
from .lighthouse_shader import LIGHTHOUSE_SHADER
from .models import CATALOG
from .voxels import FRAME, GROUND, VIOLET

CATALOG.update(MODELS)


class Lights(Belt):
    """Tools of the bearer of the lantern."""

    slots = (("7", "axe", "lantern", "Lantern"), ("8", "pick", "reinforced pickaxe", "Pickaxe"), ("9", "torch", "torches", "Torch"))
    LAMPS = 16

    def stock(self, session):
        items, world = session.world.inventory, session.campaign
        lantern = "veiled lantern" if items.get("veiled lantern") else "lantern"
        return {"axe": (lantern, items.get(lantern, 0)), "pick": ("reinforced pickaxe", items.get("reinforced pickaxe", 0)),
                "torch": ("torches", max(0, self.LAMPS-len(world.torches)) if items.get("torches") else 0)}

    def mesh(self, ui, item):
        if item not in ("lantern", "veiled lantern"):
            return super(Belt, self).mesh(ui, item)
        if item not in self.meshes:              # small enough to leave the view free, with a real light
            vertices = array("f")
            glass = LANTERN if item == "lantern" else VIOLET
            for center, extent, material in (((0, -.12, 0), (.30, .40, .30), glass), ((0, -.36, 0), (.44, .08, .44), FRAME),
                                             ((0, .12, 0), (.44, .08, .44), FRAME), ((0, .2, 0), (.26, .08, .26), FRAME),
                                             ((0, .36, 0), (.07, .24, .07), FRAME),
                                             *(((x, -.12, z), (.05, .42, .05), FRAME) for x in (-.18, .18) for z in (-.18, .18))):
                cuboid(vertices, center, extent, material)
            self.meshes[item] = ui.mesh_upload(vertices)
        return self.meshes[item]


class LighthousePlot(Gear):
    title = "The Last Lighthouse"
    save_key = "wildlands2_lighthouse_world"
    background = "#4a4a78"
    shader = LIGHTHOUSE_SHADER
    journal = JOURNAL
    session = Ascent
    spawn = (REFUGE[0]-.5, GROUND+1., REFUGE[1]-1.5)
    heading = math.atan2(3.5, -2.5)
    world, scenery, belt = Nightland, Woods, Lights
    flyer, desert = "drone", 0.
    missions = staticmethod(missions)
    extension = staticmethod(extension)
    extras = staticmethod(lighthouse_scenes.extras)
    play = staticmethod(lighthouse_scenes.play)
    air = staticmethod(lighthouse_scenes.air)

    @staticmethod
    def climate(story):
        """Hour of the sky, from 0 to 1: a long night, then the day."""
        return .92 if story.over else lighthouse_scenes.hours(story.index)

    @staticmethod
    def clouds(story, position):
        """Darkness of the place: deep in the mine, light under the trees."""
        x, y, z = position
        if x < GATE+1 and abs(z-MINE[1]) < 24 and y < GROUND+7:
            return 5
        return 1 if math.hypot(x-FOREST[0], z-FOREST[1]) < 60 else 0

    @staticmethod
    def masked(story):
        return False

    @staticmethod
    def safe(session):
        return True

    @staticmethod
    def touch(session):
        return False
