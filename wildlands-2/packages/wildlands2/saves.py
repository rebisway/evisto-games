"""Saved games: numbered versions kept by Evisto apart from the presentation, and the screen which loads them.

The progress of each scenario also stays in `ui.data`, which a loaded game replaces.
"""

import json
import time

KEEP = 20                    # newest versions kept for each scenario
ROWS, TOP, PITCH = 7, 610, 66
SHOWN = 3.                   # seconds of the message after a save
# Parts of a save which tell two games apart: the rest changes at each step of the player.
MATTERS = ("story", "campaign", "edits", "spans", "cleared", "step")


class Screen:
    """State of the list and of the message, common to all the scenarios."""

    def __init__(self):
        self.opened = False
        self.held = True         # the pointer was down at the previous frame
        self.page = 0
        self.doomed = None       # the game whose deletion waits for a second click
        self.games = []
        self.problem = ""
        self.message, self.until = "", 0.

    def click(self, pointer):
        """Whether the pointer was just pressed."""
        down = pointer is not None and bool(pointer[2])
        clicked, self.held = down and not self.held, down
        return clicked


SCREEN = Screen()


class Snapshot:
    """What `progress` reads of an interface, for a single saved value."""

    def __init__(self, key, value):
        self.data = {key: value}


def attempt(action, *args, **kwargs):
    """Result of a function of the saves and the reason of a failure."""
    try:
        return action(*args, **kwargs), ""
    except ValueError:
        return None, "Save the presentation in Evisto first."
    except AttributeError:
        return None, "Saved games need a newer version of Evisto."


def write(ui, scenario, key, value, plots, maps):
    """Keep a new version of a game. Return the reason of a failure."""
    from .progress import progress       # which imports the screens

    label = progress(Snapshot(key, value), scenario, plots, maps)[0]
    return attempt(lambda: ui.save(key, value, label=label, keep=KEEP))[1]


def save(ui, scenario, session, plots, maps):
    """Save the present game on request, with a message."""
    problem = write(ui, scenario, session.save_key, ui.data.get(session.save_key), plots, maps)
    show(ui, problem or "Game saved.")
    if not problem:
        session.event = "success"


def show(ui, text):
    SCREEN.message, SCREEN.until = text, ui.time()+SHOWN


def message(ui):
    """Text to show after a save, or an empty one."""
    return SCREEN.message if 0 <= SCREEN.until-ui.time() <= SHOWN else ""


def refresh(ui, entries):
    """Read the list again, newest first."""
    SCREEN.games, SCREEN.problem, SCREEN.doomed = [], "", None
    for title, scenario, key in entries:
        found, problem = attempt(lambda: ui.saves(key))
        SCREEN.problem = SCREEN.problem or problem
        SCREEN.games += [(game["time"], title, scenario, key, game["version"], game["label"]) for game in found or ()]
    SCREEN.games.sort(key=lambda game: (game[0], game[4]), reverse=True)


def open_list(ui, entries):
    refresh(ui, entries)
    SCREEN.opened, SCREEN.page = True, 0


def essence(value):
    return json.dumps({name: value.get(name) for name in MATTERS}, sort_keys=True)


def restore(ui, scenario, key, version, plots, maps):
    """Replace the progress by a saved game. Return whether it could be read."""
    value, problem = attempt(lambda: ui.load(key, version))
    if not value:
        SCREEN.problem = problem or "This game cannot be read."
        return False
    # The present game is kept as well, unless it is already the newest version.
    present = ui.data.get(key)
    if present and essence(present) != essence(value):
        newest, problem = attempt(lambda: ui.load(key))
        if not newest or essence(newest) != essence(present):
            problem = problem or write(ui, scenario, key, present, plots, maps)
        if problem:
            SCREEN.problem = problem
            return False
    ui.data[key] = value
    return True


def panel(ui, x, y, half, tall, over, text, size=1., enabled=True):
    ui.polygon(((x-half, y-tall), (x+half, y-tall), (x+half, y+tall), (x-half, y+tall)),
               fill="#2b4952" if over and enabled else "#1c303c", color="#eed39a" if over and enabled else "#345460")
    if text:
        ui.label(text, (x, y), "#f3edda" if enabled else "#6f8a88", size)


def draw(ui, entries, plots, maps):
    """The list of the saved games. Return the scenario to open once one is loaded."""
    screen, chosen = SCREEN, None
    ui.begin_canvas((0,1600), (0,850), height=.53, equal=False, background="#122427", mouse=True)
    pointer = ui.mouse()
    clicked = screen.click(pointer)

    def over(x, y, half, tall):
        return pointer is not None and abs(pointer[0]-x) < half and abs(pointer[1]-y) < tall

    ui.label("Load a game", (800,765), "#f3d9a1", 2.2)
    ui.label(screen.problem or ("Choose a saved game" if screen.games else "No saved game yet: press V while playing."),
             (800,690), "#9bbab6", 1.1)
    pages = max(1, -(-len(screen.games)//ROWS))
    screen.page = min(screen.page, pages-1)
    first = screen.page*ROWS
    for row, game in enumerate(screen.games[first:first+ROWS]):
        moment, title, scenario, key, version, label = game
        y = TOP-row*PITCH
        here, cross = over(740, y, 580, 29), over(1390, y, 60, 29)
        panel(ui, 740, y, 580, 29, here, "")
        ui.label(str(row+1), (180,y), "#b9d1d6", .9, "right")
        ui.label(title, (220,y+11), "#f3edda", 1.1, "right")
        ui.label(label, (220,y-13), "#9bbab6", .9, "right")
        ui.label(time.strftime("%Y-%m-%d  %H:%M", time.localtime(moment)), (1090,y), "#d0e7ca", 1., "right")
        panel(ui, 1390, y, 60, 29, cross, "Sure?" if screen.doomed == (key, version) else "Delete", .9)
        if clicked and cross:
            if screen.doomed == (key, version):
                attempt(lambda: ui.delete_save(key, version))
                refresh(ui, entries)
            else:
                screen.doomed = key, version
        elif (clicked and here or ui.key(str(row+1))) and ui.active():
            if restore(ui, scenario, key, version, plots, maps):
                chosen = scenario
            break
    if pages > 1:
        ui.label(f"{screen.page+1} / {pages}", (800,130), "#9bbab6", 1.)
        for step, x, key, text in ((-1, 680, "left", "<"), (1, 920, "right", ">")):
            possible = 0 <= screen.page+step < pages
            panel(ui, x, 130, 40, 26, over(x, 130, 40, 26), text, 1.2, possible)
            if possible and (clicked and over(x, 130, 40, 26) or ui.key(key)):
                screen.page, screen.doomed = screen.page+step, None
                break
    panel(ui, 800, 55, 160, 28, over(800, 55, 160, 28), "Back", 1.2)
    if chosen or clicked and over(800, 55, 160, 28) or ui.key("escape") or ui.key("m"):
        screen.opened = False
    ui.end_canvas()
    return chosen
