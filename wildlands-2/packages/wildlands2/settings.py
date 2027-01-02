"""Graphics quality, guidance, volumes of the sounds and of the music, kept with the presentation and shared by every scenario."""

from functools import lru_cache

from .stored import unpack

LOW, MEDIUM, HIGH = range(3)
SAVE_KEY = "wildlands2_settings"
GRADES = "Low", "Medium", "High"
AUTOMATIC = "Automatic"
GUIDED, CLUES, EXPLORATION = range(3)
GUIDANCE = "Guided", "Clues on request", "Exploration"
GUIDANCE_NOTES = ("The bottom line gives the objective, the way and the distance.",
                  "Only the world tells what to do. L gives the objective, then a clue, the place and the solution.",
                  "Only the world tells what to do. No help, no plan.")
VOLUMES = ("effects", "Effects"), ("score", "Music")     # in percent
# Share of the pixels computed along each side of the picture, by quality.
RESOLUTION = .7, .85, 1.
# Shadows of the sun, by quality: radius around the player, and pixels of their picture.
SHADOWS = (None, (28., 1024), (46., 2048))
DEFAULT = {"quality": HIGH, "automatic": True, "guidance": CLUES, "effects": 100, "score": 60, "muted": False}
FORMER = {"effects": ("sound", (0, 40, 100)), "score": ("music", (0, 30, 60))}   # settings of older versions, by position
# Valley maps, by quality: chunks drawn around the player, density of the plants and dark corners.
VALLEY = ((4, 0, False), (5, 1, True), (6, 2, True))
# Expedition worlds: detailed chunks, reach of the structures and of the tree crowns, meshing time, grass.
PLANET = ((2, 4, 110, .005, 0), (3, 5, 165, .006, 1), (3, 7, 220, .008, 2))


def read(ui):
    saved = unpack(SAVE_KEY, ui.data.get(SAVE_KEY)) or {}
    result = dict(DEFAULT)
    if saved.get("quality") in range(len(GRADES)):
        result["quality"] = saved["quality"]
        result["automatic"] = saved.get("automatic") is True
    if saved.get("guidance") in range(len(GUIDANCE)):
        result["guidance"] = saved["guidance"]
    for name, (former, values) in FORMER.items():
        value = saved.get(name)
        if isinstance(value, int) and 0 <= value <= 100:
            result[name] = value
        elif saved.get(former) in range(len(values)):
            result[name] = values[saved[former]]
    result["muted"] = saved.get("muted") is True
    return result


def write(ui, current, **changed):
    ui.data[SAVE_KEY] = {**current, **changed}


class Gauge:
    """Follows the time of the graphics card, and sets the quality when the player leaves it automatic.

    The quality only goes down when the picture is slow and the card is the cause. It goes up when there is ample room,
    but never back to a level which was too slow since the game was opened.
    """
    SETTLING, LENGTH = 180, 120              # frames left out after a change, then frames measured
    SLOW, BUSY = 1/45, .6                    # seconds between two pictures, and share of it which the card works
    AMPLE = 4.                               # milliseconds

    def __init__(self):
        self.key, self.ceiling = None, HIGH
        self.wait, self.steps, self.works = self.SETTLING, [], []

    def watch(self, ui, session, current):
        """Measure one frame of the game and change the quality after enough of them."""
        key = id(session), current["quality"]
        if key != self.key or not ui.active():
            self.key, self.wait, self.steps, self.works = key, self.SETTLING, [], []
            return
        if self.wait:
            self.wait -= 1
            return
        try:
            work = ui.gpu_time()
        except AttributeError:               # an older Evisto
            return
        if not work:                         # unknown without Vulkan
            return
        self.steps.append(ui.dt())
        self.works.append(work)
        if len(self.works) < self.LENGTH:
            return
        step, work = (sorted(values)[self.LENGTH//2] for values in (self.steps, self.works))
        self.steps, self.works, quality = [], [], current["quality"]
        if step > self.SLOW and work > self.BUSY*step*1000 and quality > LOW:
            self.ceiling = quality-1
            write(ui, current, quality=quality-1)
        elif work < self.AMPLE and step < self.SLOW and quality < self.ceiling:
            write(ui, current, quality=quality+1)


GAUGE = Gauge()


def mute(ui):
    """Silence the music or bring it back. Return the message to show."""
    current = read(ui)
    write(ui, current, muted=not current["muted"])
    return "Music on" if current["muted"] else "Music off"


@lru_cache(maxsize=None)
def graded(shader, quality):
    """The shader with its constant set to the chosen quality."""
    return shader.replace("const int QUALITY=2;", f"const int QUALITY={quality};", 1)


def apply(session, quality):
    """Set the detail of a session. The meshes are rebuilt little by little."""
    if session is None or getattr(session, "quality", HIGH) == quality:
        return
    session.quality = quality
    world = session.campaign
    if hasattr(world, "NEAR"):
        world.NEAR, world.SITES, session.scenery.reach, world.BUDGET, world.grass = PLANET[quality]
        world.dirty |= {key[:2] for key in session.mesh.handles}
    elif world:
        world.radius, world.grass, session.mesh.corners = VALLEY[quality]
        world.dirty |= world.loaded


def guidance(session):
    """What the game tells the player of a session."""
    return getattr(session, "guidance", GUIDED)


def buttons(ui):
    """The settings on one line, for a screen which already has a canvas. The volumes go up by tenths, then back to zero."""
    from .i18n import tr     # which imports this module

    current = read(ui)
    if ui.button(tr("{0}: {1}", "Graphics", AUTOMATIC if current["automatic"] else GRADES[current["quality"]])):
        # Automatic, then each level.
        last = not current["automatic"] and current["quality"] == HIGH
        write(ui, current, automatic=last, quality=HIGH if last else 0 if current["automatic"] else current["quality"]+1)
    ui.same_line()
    if ui.button(tr("{0}: {1}", "Guidance", GUIDANCE[current["guidance"]])):
        write(ui, current, guidance=(current["guidance"]+1) % len(GUIDANCE))
    for name, title in VOLUMES:
        ui.same_line()
        off = name == "score" and current["muted"]
        if ui.button(tr("{0}: {1}", title, "Muted" if off else f"{current[name]} %")):
            changed = {} if off else {name: 0 if current[name] >= 100 else min(100, current[name]//10*10+10)}
            write(ui, current, **{**({"muted": False} if name == "score" else {}), **changed})


class Window:
    """State of the window of the settings, opened from the start screen."""

    def __init__(self):
        self.opened = False
        self.unrolled = False    # the list of the languages is shown
        self.held = None         # volume whose slider follows the pointer


WINDOW = Window()


def draw(ui):
    """The window of the settings, in place of the start screen."""
    from .i18n import LANGUAGES, LOCALE, short_code      # which imports this module
    from .saves import SCREEN, panel

    ui.begin_canvas((0,1600), (0,850), height=.53, equal=False, background="#122427", mouse=True)
    pointer, current = ui.mouse(), read(ui)
    clicked = SCREEN.click(pointer)

    def over(x, y, half, tall):
        return pointer is not None and abs(pointer[0]-x) < half and abs(pointer[1]-y) < tall

    free = not WINDOW.unrolled               # the list hides what is under it
    ui.label("Settings", (800,765), "#f3d9a1", 2.2)
    for y, title, name, choices in ((680, "Graphics", "quality", (*GRADES, AUTOMATIC)), (595, "Guidance", "guidance", GUIDANCE)):
        ui.label(title, (590,y), "#9bbab6", 1.3, "left")
        for index, choice in enumerate(choices):
            x, graded = 730+index*220, name == "quality"
            here = free and over(x, y, 100, 30)
            chosen = index == (len(GRADES) if graded and current["automatic"] else current[name])
            panel(ui, x, y, 100, 30, here or chosen, choice, 1.05)
            if here and clicked and not chosen:
                changed = {name: index} if not graded else {"automatic": True} if index == len(GRADES) else {"automatic": False, name: index}
                write(ui, current, **changed)
                current.update(changed)
                ui.pressed = True
    if current["automatic"]:                 # the level at work
        x = 730+current["quality"]*220
        ui.polygon(((x-60,643), (x+60,643), (x+60,647), (x-60,647)), fill="#eed39a")
    if free:
        ui.label(GUIDANCE_NOTES[current["guidance"]], (800,200), "#c4d2b8", 1.1)
    if WINDOW.held and not (pointer is not None and pointer[2]):
        WINDOW.held, ui.pressed = None, True         # a click, at the new volume
    for row, (name, title) in enumerate(VOLUMES):
        y, off = 510-row*85, name == "score" and current["muted"]
        ui.label(title, (590,y), "#9bbab6", 1.3, "left")
        left, right = 645, 1010 if name == "score" else 1170
        if free and clicked and over((left+right)/2, y, (right-left)/2+15, 30):
            WINDOW.held = name
        if WINDOW.held == name:
            value = round(max(0., min(1., (pointer[0]-left)/(right-left)))*100)
            if value != current[name] or off:
                current.update({name: value, "muted": current["muted"] and name != "score"})
                write(ui, current)
                off = False
        at = left+(right-left)*current[name]/100
        for end, color in ((right, "#1c303c"), (at, "#4b6468" if off else "#9fd08a")):
            if end > left:
                ui.polygon(((left,y-6), (end,y-6), (end,y+6), (left,y+6)), fill=color)
        ui.circle((at,y), 15, fill="#6f8a88" if off else "#eed39a")
        ui.label(f"{current[name]} %", (right+60,y), "#6f8a88" if off else "#f3edda", 1.15)
        if name == "score":
            here = free and over(1190, y, 80, 30)
            panel(ui, 1190, y, 80, 30, here or off, "Muted  |  U", 1.)
            if here and clicked:
                mute(ui)
                ui.pressed = True
    y = 340
    ui.label("Language", (590,y), "#9bbab6", 1.3, "left")
    box = over(950, y, 320, 30)
    names = dict((short_code(code), name) for code, name in LANGUAGES)
    if WINDOW.unrolled:
        for index, (code, name) in enumerate(LANGUAGES):
            line = y-56-index*42
            here = over(950, line, 320, 21)
            panel(ui, 950, line, 320, 21, here, "")
            ui.label(name, (950,line), "#f3d9a1" if short_code(code) == LOCALE.get() else "#f3edda", 1.05)
            if here and clicked:
                ui.set_language(code)
                ui.pressed = True
    panel(ui, 950, y, 320, 30, box, names.get(LOCALE.get(), names["en"]), 1.15)
    tip = 6 if WINDOW.unrolled else -6
    ui.polygon(((1226,y-tip), (1250,y-tip), (1238,y+tip)), fill="#eed39a")
    back = free and over(800, 55, 160, 28)
    if free:
        panel(ui, 800, 55, 160, 28, back, "Back", 1.2)
    leave = ui.key("escape")
    if WINDOW.unrolled:
        WINDOW.unrolled = not (clicked or leave)
    elif clicked and box:
        WINDOW.unrolled = True
    elif clicked and back or leave or ui.key("m"):
        WINDOW.opened = False
    ui.end_canvas()
