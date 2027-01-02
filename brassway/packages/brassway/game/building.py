"""The building mode: its keys, the ghost under the reticle and what is said about it."""
import math

from ..sim.build.assembly import SITE
from ..sim.build.parts import PARTS

BUILD, NEXT, TURN, REMOVE, UNDO = "b", "n", "r", "x", "u"
MORE, LESS = "t", "g"          # setting of the part aimed at
KEYS = (BUILD, NEXT, TURN, REMOVE, UNDO, MORE, LESS)
NEAR = 4.                   # metres from the site within which the palette opens


def near_site(position):
    x0, x1, z0, z1 = SITE
    x, _, z = position
    return math.hypot(max(x0 - x, 0., x - x1), max(z0 - z, 0., z - z1)) <= NEAR


class Building:
    def __init__(self):
        self.on = False
        self.part, self.quarters = "chassis", 0
        self.ghost = None
        self.held = set()       # keys held on the last frame
        self.said = ""          # refusal of the last action, until the next one

    def _pressed(self, ui):
        held = {key for key in KEYS if ui.key_down(key)}
        pressed, self.held = held - self.held, held
        return pressed

    def update(self, game, ui, act):
        """`act`: the action key was just pressed. Returns True while the mode holds the action."""
        pressed = self._pressed(ui)
        simulation, player = game.simulation, game.simulation.player
        if simulation.ride or not near_site(player.position):
            if BUILD in pressed and not simulation.ride:
                simulation.rail.say("build_far")
            self.on, self.ghost = False, None
            return False
        if BUILD in pressed:
            self.on, self.said = not self.on, ""
        if not self.on:
            self.ghost = None
            return False
        assembly = simulation.assembly
        eye, target = simulation.eye(), simulation.target()
        way = tuple(t - e for e, t in zip(eye, target))
        if pressed or act:
            self.said = ""
        if NEXT in pressed:
            order = list(PARTS)
            self.part = order[(order.index(self.part) + 1) % len(order)]
        if TURN in pressed:
            self.quarters = (self.quarters + 1) % 4
        if UNDO in pressed:
            assembly.undo()
        if REMOVE in pressed:
            self.said = assembly.remove(assembly.aimed(eye, way))
        for key, sense in ((MORE, 1), (LESS, -1)):
            if key in pressed:
                self.said = assembly.adjust(assembly.aimed(eye, way), sense)
        self.ghost = assembly.ghost(self.part, eye, way, self.quarters, player.position)
        if act and assembly.place(self.ghost):
            self.ghost = assembly.ghost(self.part, eye, way, self.quarters, player.position)
        return True
