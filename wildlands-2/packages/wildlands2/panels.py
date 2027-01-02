"""Instruments of the valley drawn over the view: archives, star chart, building yards and the portal."""

from . import levers
from .archives import CAPSULES, RECORDS
from .i18n import tr, translate
from .kits import WIDE, Bar, pictogram, plate
from .observatory import BIRD, FAINT
from .reconstruction import DIALOGUE, PROJECTS

INK, GOLD, EDGE, GREEN = "#f3edda", "#f0bf62", "#4b6a76", "#7dd69a"
MEMORIES = {"Water": "drop", "Sky": "star", "Mine": "crystal", "City": "house", "Departure": "rocket"}
STAR = 92                    # from one place of the star chart to the next


def key(ui, x, y, name, icon, lit=True):
    """A key with what it does."""
    plate(ui, x, y, 46, 26, GOLD if lit else EDGE)
    ui.label(name, (x-22, y), INK if lit else "#6f8a88", 1.2)
    pictogram(ui, icon, x+16, y, 34)


def yard(ui, x, y, built, count, done=None):
    """Rows of a building yard seen from above, and its supports."""
    tall = min(20, 150/count)
    plate(ui, x, y, 96, count*tall/2+12)
    for row in range(count):
        line = y+(count/2-row-.5)*tall
        plate(ui, x, line, 82, tall/2-2, GOLD if row in built else EDGE, "#996338" if row in built else "#22343d", 1)
    if done is not None:
        for index in range(4):
            ui.circle((x+(-70 if index % 2 else 70), y+(-1 if index//2 else 1)*count*tall/2), 9, fill=GREEN if index < done else "#22343d", color=EDGE)


def counter(ui, x, y, icon, text, met=False):
    plate(ui, x, y, 60, 24, GREEN if met else EDGE, "#1d4a3ae0" if met else "#16272fd8")
    pictogram(ui, icon, x-34, y, 34)
    ui.label(text, (x+20, y), INK, 1.1)


def over(ui, height):
    ui.begin_canvas((0, WIDE), (0, height), over=True, equal=False)


class Instruments:
    """One frame of the instrument in reach. Each method returns whether the world has changed."""

    def __init__(self, ui, session, eye, focus, height, active):
        self.ui, self.session, self.eye, self.focus, self.height, self.active = ui, session, eye, focus, height, active
        self.world, self.position = session.world, session.local_position()

    def place(self, cell):
        campaign = self.session.campaign
        return campaign.district_for_play(self.session.position).position(cell) if campaign else cell

    def controls(self, cell, title, labels, lit=()):
        return levers.draw(self.ui, self.place(cell), self.eye, self.focus, self.height, title, labels, self.active, lit, self.session.pointed)

    # Observatory.
    def sky(self, x, y, step):
        """The stars seen through the telescope."""
        ui = self.ui
        ui.circle((x, y), step*2.55, fill="#080f21", color="#56718e", width=4)
        for stars, size, color in ((FAINT, .05, "#576982"), (BIRD, .17, "#2b4667"), (BIRD, .09, "#f8eaca")):
            for column, row in stars:
                ui.circle((x+(column-1.5)*step, y-(row-1.5)*step), step*size, fill=color)

    def telescope(self):
        over(self.ui, self.height)
        self.sky(WIDE-270, self.height/2, 84)
        self.ui.end_canvas()

    def chart(self):
        """Sixteen places around the table: the middle of the view or the key 1 marks one."""
        ui, world, height = self.ui, self.world, self.height
        cell = world.layout["stations"]["chart"]
        x, y, z = self.place(cell)
        seen = levers.project((x+.5, y+1.3, z+.5), self.eye, self.focus, height)
        half, changed = 2*STAR, False
        cx, cy = (max(half+20, min(WIDE-half-20, seen[0])), max(half+80, min(height-half-20, seen[1]))) if seen else (WIDE/2, height/2)
        over(ui, height)
        plate(ui, cx, cy, half+8, half+8, EDGE, "#080f21e0")
        for row in range(4):
            for column in range(4):
                a, b = cx+(column-1.5)*STAR, cy-(row-1.5)*STAR
                aimed, marked = abs(a-WIDE/2) < STAR/2 and abs(b-height/2) < STAR/2, (column, row) in world.stars
                plate(ui, a, b, STAR/2-4, STAR/2-4, GOLD if aimed else "#22344a", "#2b495280" if aimed else "#0c1830", 4 if aimed else 1)
                if marked:
                    pictogram(ui, "star", a, b, 52, "#080f21")
                else:
                    ui.circle((a, b), 4, fill="#56718e")
                if aimed and self.active:
                    levers.AIM.on = True
                    if self.session.pointed or ui.key("1"):
                        changed = world.toggle_star(self.position, (column, row)) or changed
        key(ui, cx, cy-half-42, "E", "check", len(world.stars) == len(BIRD))
        ui.end_canvas()
        return changed

    def map(self):
        ui, x, y = self.ui, WIDE-290, self.height/2
        over(ui, self.height)
        plate(ui, x, y, 250, 150, EDGE, "#0c2533f0")
        points = [(x+(a-5)*46, y+(b-2.5)*46) for a, b in ((2, 1.3), (4, 2.1), (5, 3.6), (7.5, 2.8))]
        ui.polyline(points, "#4dd7ed", 4)
        for point in points:
            ui.circle(point, 9, fill="#a9f4f3")
        pictogram(ui, "crystal", points[-1][0], points[-1][1]+40, 40)
        ui.label("Mine", (points[-1][0], points[-1][1]-28), GOLD, 1.1)
        ui.end_canvas()

    # Archives.
    def projection(self):
        """The capsules around the projector, and the tray above with those already set."""
        ui, world = self.ui, self.world
        used = self.controls(world.layout["projector"], "", (*CAPSULES, "Clear tray"), [index in world.order for index in range(5)])
        over(ui, self.height)
        for slot in range(5):
            x, y = WIDE/2+(slot-2.5)*78, self.height-50
            plate(ui, x, y, 33, 33, GOLD if slot < len(world.order) else EDGE)
            if slot < len(world.order):
                pictogram(ui, MEMORIES[CAPSULES[world.order[slot]]], x, y, 48)
        key(ui, WIDE/2+220, self.height-50, "E", "eye", len(world.order) == 5)
        ui.end_canvas()
        if used is None:
            return False
        return world.clear_order(self.position) if used == 5 else world.queue_capsule(self.position, used)

    def playback(self):
        ui = self.ui
        over(ui, self.height)
        plate(ui, WIDE/2, 150, 560, 130)
        for line, index in enumerate(self.world.order):
            y = 250-line*50
            pictogram(ui, MEMORIES[CAPSULES[index]], 285, y, 40)
            ui.label(RECORDS[index], (325, y), INK, 1.15, "right")
        ui.end_canvas()

    def calibration(self):
        return self.signal("calibration", ("Low note", "Middle note", "High note"), (), "note")

    def return_mode(self):
        mode = self.world.mode
        return self.signal("return_mode", ("Observe", "Welcome"), (mode == 0, mode == 1), "check")

    def signal(self, name, labels, lit, icon):
        used = self.controls(self.world.layout[name], "", labels, lit)
        over(self.ui, self.height)
        key(self.ui, WIDE/2, 50, "E", icon)
        self.ui.end_canvas()
        return used is not None and self.world.set_control(self.position, used)

    # Sanctuary.
    def foundation(self):
        ui, world = self.ui, self.world
        over(ui, self.height)
        yard(ui, WIDE/2, 150, world.rows_built, 9, len(world.supports))
        key(ui, WIDE/2+165, 150, "E", "hammer")
        ui.end_canvas()

    def portal(self):
        """The five feeds, the landing zone, and the confirmation."""
        ui, world = self.ui, self.world
        clear = world.clear_arrival()
        used = self.controls(world.layout["console"], "Open the portal", ("Open the portal",), (all(world.power) and clear,))
        over(ui, self.height)
        for index, on in enumerate((*world.power, clear)):
            x = WIDE/2+(index-2.5)*72
            plate(ui, x, self.height-50, 30, 30, GREEN if on else EDGE, "#1d4a3ae0" if on else "#16272fd8")
            pictogram(ui, "bolt" if index < 5 else "path", x, self.height-50, 42)
        ui.end_canvas()
        return (used is not None or self.active and ui.key("enter")) and world.interact(self.position, "open")

    def yards(self, post, panel):
        """Salvage, quarters, and the builder or the yard in reach."""
        ui, session, top = self.ui, self.session, self.height-38
        finished = sum(post.complete(index) for index in range(len(PROJECTS)))
        kind, index = panel or (None, 0)
        name, quarter, plan, cost, builder, _, depth = PROJECTS[index]
        offered = kind == "builder" and session.talking == index
        trading = offered and not post.complete(index) and index not in post.plans
        used = self.controls(builder, tr("Trade {0} salvage for {1}", cost, plan), ("Trade",)) if trading else None
        over(ui, self.height)
        counter(ui, WIDE/2-66, top, "crate", str(post.salvage))
        counter(ui, WIDE/2+66, top, "house", f"{finished}/{len(PROJECTS)}", finished == len(PROJECTS))
        if post.message and kind:
            Bar.name(ui, post.message, WIDE/2, top-50)
        if offered:
            text = (tr("{0}: The {1} is open again. Thank you.", name, quarter.lower()) if post.complete(index) else
                    tr("{0}: Bring salvage to the {1} foundation. Each row costs one.", name, quarter.lower()) if index in post.plans else
                    tr("{0}: {1}", name, DIALOGUE[index]))
            Bar.name(ui, text, WIDE/2, 40)
        elif kind == "builder":
            key(ui, WIDE/2, 50, "E", "person")
            Bar.name(ui, name, WIDE/2, 96)
        elif kind == "site":
            yard(ui, WIDE/2, 110, post.rows[index], depth)
            Bar.name(ui, quarter, WIDE/2, 30)
            if not post.complete(index):
                key(ui, WIDE/2+165, 110, "E", "hammer", post.salvage > 0)
        ui.end_canvas()
        if kind != "builder":
            session.talking = None
        return bool(trading and (used is not None or self.active and ui.key("t"))) and post.trade(self.position, index)


def draw(ui, session, name, post, eye, focus, height, active):
    """Draw the instrument called `name`, or the yards of `post`. Return whether the world has changed."""
    frame = Instruments(ui, session, eye, focus, height, active)
    if post:
        return bool(frame.yards(post, post.panel(frame.position)))
    return bool(name and getattr(frame, name)())
