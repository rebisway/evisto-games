"""What the windows beside the scene have in common: their place, their title, their headings and their cross."""
from .toolbar import EDGE, PALE, TEXT, Panel

SHARE = .36                 # of the width of the scene
WIDE = 600.                 # units of a window
MARGIN = 18.


class Window(Panel):
    title = key = ""        # names of the title in the texts, and key which closes it

    def draw(self, ui, tr, game, place, ratio):
        """The window of a place, its height being about `ratio` times its width. False when the player closes it."""
        # a drawing a little too high would have a scroll bar come and go at each frame
        self.begin(ui, WIDE, WIDE * ratio, "#1B2226", fill=True)
        self.text(tr(self.title), 10, 26, TEXT, 1.3)
        closed = self.button("give_up", f"{tr('close_window')} ({self.key})", WIDE - 50, 6, 42)
        self.fill(tr, game, place)
        self.end()
        return not closed

    def fill(self, tr, game, place):
        """What it shows, from 58 units under its top."""

    def heading(self, text, y, note=""):
        """A line of title, a note at its end. Gives the place of what comes under it."""
        self.text(text, 10, y + 10, EDGE, .95)
        if note:
            self.text(note, WIDE - 10, y + 10, PALE, .8, "left")
        self.box(MARGIN, y + 24, WIDE - 2 * MARGIN, 1, "#46545B")
        return y + 32

    def words(self, text, x, y):
        """A button made of words. True when it is clicked."""
        wide = 8.4 * len(text) + 24
        over = self.over(x, y, wide, 28)
        self.box(x, y, wide, 28, "#3D4B53" if over else "#2C363C", EDGE if over else "#46545B")
        self.text(text, x + wide / 2, y + 14, TEXT, .85, "center")
        return over and self.clicked
