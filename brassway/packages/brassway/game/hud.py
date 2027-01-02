"""What is written on screen. Reads the simulation and never changes it."""
import math

from ..sim.boiler import WORKING
from ..sim.documents import PAPERS
from ..sim.level import zone
from ..render.landing import CAUSES
from ..sim.mission import gauge
from ..sim.winch import MOTOR_TORQUE, PARTS as WINCH_PARTS
from . import art, pages
from .controls import ZOOM
from .building import BUILD, LESS, MORE, NEXT, REMOVE, TURN, UNDO
from .controls import ACT, SHOE

SHAPE = 0.55            # height of the overlay for a width of 1, the shape of the view
INK, SHADE = "#FFF3D6", "#1D1712CC"
TITLE, PEN = "#7A3E12", "#2C1D10"    # written on the paper of the notebook
CHAR = 0.75             # mean width of a character, in the units of the overlay


def prompt(tr, rail, position, target):
    """What the action would do on the aimed thing."""
    if target.startswith("drum_"):
        return tr("turn_drum")
    if target.startswith("paper_"):
        return tr("read")
    if target == "winch":
        missing = WINCH_PARTS[len(rail.lift.winch.fitted):]
        return tr("fit", tr("winch_" + missing[0])) if missing else tr("winch_ready")
    if target == "chock":
        return tr("chock_remove" if rail.freight.chocked else "chock_set")
    if target == "nacelle":
        return tr("nacelle_" + ("load" if rail.freight.nacelle == "stand" else
                                "hangar" if rail.cargo == "high" else "unload"))
    if target == "cart":
        return tr("cart_braked" if rail.freight.braked else "cart_push")
    if target == "boiler":
        return tr("shovel")
    if target == "tipper":
        tipper = rail.freight.tipper
        return "" if tipper.busy else tr("tip_skip" if tipper.loaded else "lift_balls")
    if target == "lever":
        return tr("lever_" + rail.switches["points"])
    if target == "brake":
        return tr("release" if rail.braked else "apply")
    if target == "lock":
        return tr("unlock" if rail.lift.locked else "lock")
    if target in ("up", "down"):
        return tr("stop" if rail.lift.motion else target)
    if target.startswith("call_"):
        return tr("call")
    if target == "step":
        return tr("board")
    if target == "wagon":
        if rail.braked:
            return tr("braked")
        return tr("push" if rail.push_side(position) else "push_end")
    return ""


def keycap(ui, key, center, side=3.6):
    ui.sprite(art.KEY, center, width=side, height=side)
    ui.label(key.upper(), center, INK, side / 3.6, "center")


def tiles(ui, tr, choices, height):
    """A row of square buttons: the icon, the key on its corner and the word under it."""
    for i, (key, name, *word) in enumerate(choices):
        x = 50 + 9 * (i - (len(choices) - 1) / 2)
        ui.sprite(art.TILE, (x, height), width=5.6, height=5.6)
        art.icon(ui, name, (x, height), 3.6)
        keycap(ui, key, (x - 2.6, height + 2.6), 2.8)
        for shift, color in ((0.14, "#000000"), (0., INK)):       # a shadow keeps the word readable
            ui.label(tr("key_" + (word[0] if word else name)), (x + shift, height - 4 - shift), color, 0.95, "center")


def banner(ui, text, height, key=""):
    """One line on a strip as wide as its text, after the key which acts."""
    if key:                         # the keycap already names it
        for lead in (f"{key.upper()} : ", f"{key.upper()}: "):
            if text.startswith(lead):
                text = text[len(lead):].capitalize()
    half = min(49., len(text) * CHAR / 2 + 2.5)
    end = 2.8                       # each end keeps its shape, the middle is stretched
    for column, x, wide in ((0, 50 - half + end / 2, end), (1, 50, 2 * half - 2 * end),
                            (2, 50 + half - end / 2, end)):
        ui.sprite(art.BANNER, (x, height), width=wide, height=end, part=(column, 0, 3, 1))
    ui.label(text, (50, height), INK, 1., "center")
    if key:
        keycap(ui, key, (50 - half - 2.4, height))


def leaving(tr, simulation):
    """What the action does for a seated rider aiming at nothing."""
    why, spot = simulation.exit_offer()
    return tr("notice_" + why) if why else tr("leave", tr("place_" + zone(spot)))


def palette(ui, tr, simulation, building, measure=""):
    """The buttons of the mode under the chosen part and what is left of it. `measure` tells the ruler of the
    adjustable part aimed at: its two buttons then join the row."""
    banner(ui, tr("build_part", tr("part_" + building.part), simulation.assembly.left(building.part)), 12.6)
    adjust = ((MORE, "more"), (LESS, "less")) if measure else ()
    tiles(ui, tr, ((ACT, "place"), (NEXT, "next"), (TURN, "turn"), *adjust, (REMOVE, "remove"), (UNDO, "undo"),
                   (BUILD, "close")), 6)
    if measure:
        banner(ui, measure, 16.5)


def winch_panel(ui, tr, lift):
    """What the transmission gives, loaded and empty, and the keys which change it."""
    winch = lift.winch
    banner(ui, tr("winch_figures", winch.ratio, winch.falls, f"{winch.speed:.2f}", round(winch.torque(True)),
                  round(winch.torque(False)), round(MOTOR_TORQUE)), 12.6)
    tiles(ui, tr, ((MORE, "more"), (LESS, "less"), (TURN, "turn", "falls"), (REMOVE, "remove")), 6)


def sight(simulation):
    eye = simulation.eye()
    return eye, tuple(t - e for e, t in zip(eye, simulation.target()))


def reading(tr, assembly, ident):
    """What the ruler tells about an adjustable part of the gauge."""
    value = assembly.setting(ident)
    return "" if value is None else tr("ruler_" + assembly.instances[ident].part, value)


def notebook(ui, tr, simulation, high):
    """The notes of the mission and what remains to do."""
    campaign = simulation.campaign
    kept = ["✔ " + tr(f"paper_{name}_title") for name in PAPERS if name in campaign.read]
    if campaign.index:                  # nothing is told: what was read and seen has to do
        lines = [tr("mission_" + campaign.mission[0]), *kept]
        lines += [tr("campaign_done")] if campaign.finished else []
        page(ui, lines, high)
        return
    notes = simulation.survey.notes
    lines = [tr("book_title")]
    lines += [tr("book_" + name, notes[name]) if name in notes else tr("book_blank_" + name) for name in gauge.NOTES]
    page(ui, lines + kept, high)


def page(ui, lines, high):
    """A page of the notebook, a taller sheet when there is much to write."""
    tall = max(25., min(high - 8, 3.5 * len(lines) + 8))
    middle = high - 5.5 - tall / 2
    ui.sprite(art.NOTEBOOK, (50, middle), width=60, height=tall)
    step = min(3.5, (tall - 6) / max(1, len(lines) - 1))
    for row, line in enumerate(lines):
        ui.label(line, (51, middle + tall / 2 - 3 - step * row), TITLE if not row else PEN, 1., "center")


def paper(ui, name, high, zoom=1.):
    """A paper held up: nothing but its drawing, which the wheel brings closer."""
    middle = high / 2
    ui.sprite(art.NOTEBOOK, (50, middle), width=64 * zoom, height=46 * zoom)
    pages.draw(ui, name, (50 + zoom, middle), 1.6 * zoom)


def overlay(ui, tr, simulation, captured, target="", building=None, game=None):
    """Reticle and messages over the view."""
    wide, high = 100., 100. * SHAPE
    middle = wide / 2, high / 2
    ui.begin_canvas((0, wide), (0, high), height=None, over=True)
    rail = simulation.rail
    # One line at the top, one under the reticle, one at the bottom: the middle of the view stays clear
    # A lamp of the landing tells these refusals
    top = tr("notice_" + rail.notice) if rail.notice and rail.notice not in CAUSES else ""
    if not top and not captured:
        top = tr("click")
    if top:
        banner(ui, top, high - 3)
    if not simulation.paused:
        ui.circle(middle, 0.45, SHADE, 4)
        ui.circle(middle, 0.45, INK, 1.5)
        if target == "gauge" and game and game.reading in simulation.assembly.instances:
            why = game.refusal or gauge.missing(simulation.assembly)
            text = tr("gauge_" + why) if why else tr("gauge_push")
            ruler = reading(tr, simulation.assembly, game.reading)
            banner(ui, " · ".join(filter(None, (ruler, text))), middle[1] - 5, "" if why else ACT)
        elif target:
            if target == "boiler":
                boiler = rail.lift.winch.boiler
                banner(ui, tr("boiler_figures", f"{boiler.pressure:.1f}", round(WORKING), math.ceil(boiler.coal),
                              tr("valve_open" if boiler.open else "valve_shut")), 12.6)
                tiles(ui, tr, ((TURN, "turn", "shut" if boiler.open else "open"),), 6)
            if target == "cart":
                tiles(ui, tr, ((TURN, "turn", "untie" if rail.freight.tied else "tie"),
                               (SHOE, "brake", "release" if rail.freight.braked else "brake")), 6)
            if target == "nacelle" and rail.freight.nacelle == "wagon":
                tiles(ui, tr, ((TURN, "turn", "untie" if rail.freight.strapped else "tie"),), 6)
            if target == "winch":
                winch_panel(ui, tr, rail.lift)
            banner(ui, prompt(tr, rail, simulation.player.position, target),
                   7 if target.startswith(("paper_", "drum_")) else middle[1] - 5,        # clear of the drawing
                   "" if target == "winch" and len(rail.lift.winch.fitted) == len(WINCH_PARTS)
                   or target == "cart" and rail.freight.braked else ACT)
        if game and game.notebook:
            notebook(ui, tr, simulation, high)
        elif game and game.paper:
            paper(ui, game.paper, high, game.zoom)
        if building and building.on:
            reason = building.said or (building.ghost.reason if building.ghost else "")
            if reason:
                banner(ui, tr("build_" + reason), middle[1] + 6)     # above the reticle, clear of the ruler
            ident = simulation.assembly.aimed(*sight(simulation))
            palette(ui, tr, simulation, building,
                    "" if ident is None else reading(tr, simulation.assembly, ident))
        if simulation.ride and simulation.ride.seated:
            action = simulation.lift_action()
            parts = [tr("drive")] + ([tr("request_" + action)] if action else [])
            # A refusal already shown as a notice is not written twice
            if not target and not rail.notice.startswith("ride_"):
                parts.insert(0, leaving(tr, simulation))
            banner(ui, " · ".join(parts), 3)
    ui.end_canvas()
