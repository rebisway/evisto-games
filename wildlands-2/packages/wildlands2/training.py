"""Second room of the tutorial: a board to read, pieces to choose and place, a machine to set."""

from array import array
import math

from . import kits, levers
from .finale import cuboid
from .signs import BASE, EYE, MIDDLE, Board, parts_board
from .world import PLANK

ENTRY, EXIT, DEPTH = 23, 39, 46      # rows of the two doors, then length of the clearing
SITE = (3, 25, 13, 32)               # columns where pieces fit: x0, z0, x1, z1, inclusive
MACHINE = (8, 1, 35)
TURNS, START = 8, 3                  # steps of the needle for a whole turn, and its first place
READ, CHOOSE, PLACE, SET = 7, 8, 9, 10      # steps of the tutorial in this room
BOARDS = (((5.5, 1, 31.5), ("hammer", "arrow", "bed"), READ, PLACE),
          ((11.5, 1, 36.5), ("hand", "gear", "arrow", "door"), SET, SET))
GOLD, PALE, DARK = BASE+5, BASE+3, BASE+6


class Site:
    """The pieces of the lesson, with the interface which the bar expects."""
    kit, looks = ("plank", "bed"), {"bed": PLANK}
    labels = {"plank": "Plank", "bed": "Bed"}
    plan_of = None

    def __init__(self):
        self.piece, self.pieces = "plank", {}

    def refused(self, world, cell, player):
        x, y, z = cell
        x0, z0, x1, z1 = SITE
        return (not (x0 <= x <= x1 and z0 <= z <= z1 and 1 <= y <= 3) or world.block(*cell) is not None
                or self.piece == "bed" and (y != 1 or "bed" in self.pieces.values())
                or y <= 2 and abs(player[0]-x-.5) < .8 and abs(player[2]-z-.5) < .8)


class Training:
    def __init__(self):
        self.site, self.needle, self.seen = Site(), START, 0.
        self.boards = []
        for index, (place, parts, first, last) in enumerate(BOARDS):
            board = Board()
            board.key, board.place = ("lesson", index), place
            board.make = lambda quarter, parts=parts: parts_board(parts)
            board.face((8.5, 1, 24.5))
            self.boards.append((board, first, last))

    def reads(self, session, dt):
        """Whether the player has looked at the first board from close for a moment."""
        x, y, z = session.position
        a, b, c = self.boards[0][0].place
        way = a-x, b+MIDDLE-y-EYE, c-z
        away = math.hypot(*way)
        ahead = session.controls.facing(session.yaw)
        aimed = away < 8 and sum(p*q for p, q in zip(way, ahead)) > .93*away
        self.seen = self.seen+dt if aimed else 0.
        return self.seen > .8

    def draws(self, ui, session):
        meshes, step, result = session.finale_meshes, session.step, []
        for board, first, last in self.boards:
            if first <= step <= last:
                result += [{name: value for name, value in draw.items() if name != "params"}
                           for draw in board.draws(ui, session, lambda place: None)]
        for (x, y, z), kind in self.site.pieces.items():
            if kind == "bed":
                mesh, _ = kits.mesh(ui, session, kind, PLANK)
                tall = max(center[1]+extent[1]/2 for center, extent, _ in kits.parts(kind, PLANK))
                result.append({"mesh": mesh, "at": (x+.5, y+tall/2, z+.5), "scale": tall/1.5*1.002})
        key = ("lesson dial", self.needle)
        if key not in meshes.handles:
            vertices = array("f")
            cuboid(vertices, (0, 0, 0), (1.5, 1.5, .1), DARK)
            cuboid(vertices, (0, .64, -.08), (.2, .2, .08), GOLD)
            angle = math.tau*self.needle/TURNS
            for index in range(9):           # wider at its foot, seen from the south
                wide = .2-.014*index
                cuboid(vertices, (.055*index*math.sin(angle), .055*index*math.cos(angle), -.1), (wide, wide, .06), PALE)
            meshes.handles[key] = ui.mesh_upload(vertices)
        x, y, z = MACHINE
        result.append({"mesh": meshes.handles[key], "at": (x+.5, y+1.15, z-.07)})
        if step in (CHOOSE, PLACE):
            cell, before = session.trace()
            if before:
                result += kits.outline(ui, meshes, [before], not self.site.refused(session.world, before, session.position))
        return result

    def controls(self, ui, session, eye, focus, height, active):
        """The bar or the controls of the machine, over the view. Return whether something has changed."""
        site = self.site
        if session.step in (CHOOSE, PLACE):
            chosen = kits.BAR.draw(ui, session, height, site, [("Bed", int("bed" in site.pieces.values()), 1)], None, active)
            if chosen and chosen != "plan":
                site.piece = chosen
                return True
        elif session.step == SET:
            x, _, z = session.position
            near = math.hypot(MACHINE[0]+.5-x, MACHINE[2]+.5-z) < 4
            used = levers.draw(ui, MACHINE, eye, focus, height, "", ("Turn left", "Turn right"), active, (), session.pointed) if near else None
            session.pointed = False
            if used is not None:
                self.needle = (self.needle+(1 if used else -1)) % TURNS
                return True
        return False
