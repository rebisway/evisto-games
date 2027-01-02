"""What is written on screen. Reads the simulation and never changes it."""
from ..sim.level import zone
from ..sim.mission import gauge

SHAPE = 0.55            # height of the overlay for a width of 1, the shape of the view
INK, SHADE, BRASS = "#FFF3D6", "#1D1712CC", "#B98F42"
CHAR = 0.75             # mean width of a character, in the units of the overlay


def prompt(tr, rail, position, target):
    """What the action would do on the aimed thing."""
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


def banner(ui, text, height):
    """One line on a strip as wide as its text."""
    half = min(49., len(text) * CHAR / 2 + 2.5)
    ui.polygon([(50 - half, height - 1.4), (50 + half, height - 1.4), (50 + half, height + 1.4), (50 - half, height + 1.4)],
               SHADE, BRASS)
    for x in (50 - half + 0.7, 50 + half - 0.7):
        ui.circle((x, height), 0.22, BRASS, 1, BRASS)
    ui.label(text, (50, height), INK, 1., "center")


def leaving(tr, simulation):
    """What the action does for a seated rider aiming at nothing."""
    why, spot = simulation.exit_offer()
    return tr("notice_" + why) if why else tr("leave", tr("place_" + zone(spot)))


def palette(tr, simulation, building):
    """The chosen part, what is left of it and the keys of the mode."""
    return " · ".join((tr("build_part", tr("part_" + building.part), simulation.assembly.left(building.part)),
                       tr("build_keys")))


def sight(simulation):
    eye = simulation.eye()
    return eye, tuple(t - e for e, t in zip(eye, simulation.target()))


def reading(tr, assembly, ident):
    """What the ruler tells about an adjustable part of the gauge."""
    value = assembly.setting(ident)
    return "" if value is None else tr("ruler_" + assembly.instances[ident].part, value)


def notebook(ui, tr, simulation, high):
    """The notes of the mission and what remains to do."""
    notes = simulation.survey.notes
    why = gauge.missing(simulation.assembly)
    todo = ("done" if simulation.survey.done else "access" if "width" in notes else why or "push")
    lines = [tr("book_title")]
    lines += [tr("book_" + name, notes[name]) if name in notes else tr("book_blank_" + name) for name in gauge.NOTES]
    lines.append(tr("todo_" + todo))
    top = high - 8
    ui.polygon([(20, top + 3), (80, top + 3), (80, top - 3.4 * len(lines)), (20, top - 3.4 * len(lines))], SHADE, BRASS)
    for row, line in enumerate(lines):
        ui.label(line, (50, top - 3.4 * row), BRASS if not row else INK, 1., "center")


def overlay(ui, tr, simulation, captured, target="", building=None, game=None):
    """Reticle and messages over the view."""
    wide, high = 100., 100. * SHAPE
    middle = wide / 2, high / 2
    ui.begin_canvas((0, wide), (0, high), height=None, over=True)
    rail = simulation.rail
    # One line at the top, one under the reticle, one at the bottom: the middle of the view stays clear
    top = tr("notice_" + rail.notice) if rail.notice else ""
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
            banner(ui, " · ".join(filter(None, (ruler, text))), middle[1] - 5)
        elif target:
            banner(ui, prompt(tr, rail, simulation.player.position, target), middle[1] - 5)
        if game and game.notebook:
            notebook(ui, tr, simulation, high)
        if building and building.on:
            reason = building.said or (building.ghost.reason if building.ghost else "")
            if reason:
                banner(ui, tr("build_" + reason), middle[1] - 5)
            banner(ui, palette(tr, simulation, building), 3)
            ident = simulation.assembly.aimed(*sight(simulation))
            if ident is not None and reading(tr, simulation.assembly, ident):
                banner(ui, reading(tr, simulation.assembly, ident) + " · " + tr("ruler_keys"), 6.5)
        if simulation.ride and simulation.ride.seated:
            action = simulation.lift_action()
            parts = [tr("drive")] + ([tr("request_" + action)] if action else [])
            # A refusal already shown as a notice is not written twice
            if not target and not rail.notice.startswith("ride_"):
                parts.insert(0, leaving(tr, simulation))
            banner(ui, " · ".join(parts), 3)
    ui.end_canvas()
