"""What is written on screen. Reads the simulation and never changes it."""
from ..sim.level import zone

SHAPE = 0.53            # height of the overlay for a width of 1, the shape of the view
INK, SHADE = "#FFF6E2", "#11171AC0"
CHAR = 0.75             # mean width of a character, in the units of the overlay


def bar(ui, tr, simulation):
    """The line above the view. Returns the button clicked: "pause", "save", "load" or ""."""
    clicked = ""
    # The text after ## is hidden and keeps the same control in both languages and states
    for name, label in (("pause", "resume" if simulation.paused else "pause"), ("save", "save"), ("load", "load")):
        if ui.button(f"{tr(label)}##{name}"):
            clicked = name
        ui.same_line()
    ui.text(tr("keys"))
    return clicked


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
    half = min(49., len(text) * CHAR / 2 + 1.5)
    ui.polygon([(50 - half, height - 1.4), (50 + half, height - 1.4), (50 + half, height + 1.4), (50 - half, height + 1.4)],
               SHADE, SHADE)
    ui.label(text, (50, height), INK, 1., "center")


def leaving(tr, simulation):
    """What the action does for a seated rider aiming at nothing."""
    why, spot = simulation.exit_offer()
    return tr("notice_" + why) if why else tr("leave", tr("place_" + zone(spot)))


def overlay(ui, tr, simulation, captured, target=""):
    """Reticle and messages over the view."""
    wide, high = 100., 100. * SHAPE
    middle = wide / 2, high / 2
    ui.begin_canvas((0, wide), (0, high), height=None, over=True)
    rail = simulation.rail
    # One line at the top, one under the reticle, one at the bottom: the middle of the view stays clear
    top = tr("notice_" + rail.notice) if rail.notice else ""
    if not top and not captured and not simulation.paused:
        top = tr("click")
    if top:
        banner(ui, top, high - 3)
    if simulation.paused:
        ui.polygon([(38, middle[1] - 3), (62, middle[1] - 3), (62, middle[1] + 3), (38, middle[1] + 3)], SHADE, SHADE)
        ui.label(tr("paused"), middle, INK, 2., "center")
    else:
        ui.circle(middle, 0.45, SHADE, 4)
        ui.circle(middle, 0.45, INK, 1.5)
        if target:
            banner(ui, prompt(tr, rail, simulation.player.position, target), middle[1] - 5)
        if simulation.ride and simulation.ride.seated:
            action = simulation.lift_action()
            parts = [tr("drive")] + ([tr("request_" + action)] if action else [])
            # A refusal already shown as a notice is not written twice
            if not target and not rail.notice.startswith("ride_"):
                parts.insert(0, leaving(tr, simulation))
            banner(ui, " · ".join(parts), 3)
    ui.end_canvas()
