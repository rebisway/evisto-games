"""A flat drawing over a picture of the view which takes clicks, measured from its top left corner.

The engine gives no clicks to a canvas laid over the view, hence the picture.

Steampunk kept plain: thin brass frame, rivets, copper edges and one small gear on the plate.
"""
import math

from ..render.view import PICTURE
from . import art

WIDE = 1000.
INK, DIM, BRASS = "#FFF3D6", "#C9BFA6", "#E0B45A"
SHADE = "#120E0BE0"


class Panel:
    def __init__(self):
        self.down = False

    def begin(self, ui, shape):
        """`shape` is the height of the view for a width of 1."""
        self.ui, self.high = ui, WIDE * shape
        ui.begin_canvas((0, WIDE), (0, self.high), height=None, mouse=True)
        ui.sprite(PICTURE, (WIDE / 2, self.high / 2), width=WIDE, height=self.high)
        pointer = ui.mouse()
        self.pointer = (pointer[0], self.high - pointer[1]) if pointer else None
        pressed = bool(pointer and pointer[2])
        self.clicked, self.down = pressed and not self.down, pressed

    def end(self):
        self.ui.end_canvas()

    def over(self, x, y, wide, high):
        return bool(self.pointer) and 0 <= self.pointer[0] - x < wide and 0 <= self.pointer[1] - y < high

    def box(self, x, y, wide, high, fill, edge=None, thick=1.5):
        top, low = self.high - y, self.high - y - high
        self.ui.polygon([(x, low), (x + wide, low), (x + wide, top), (x, top)], fill, edge or fill, thick)

    def plate(self, x, y, wide, high):
        """A dark plate in a double brass frame with its four rivets."""
        self.box(x, y, wide, high, SHADE, BRASS, 3)
        self.box(x + 7, y + 7, wide - 14, high - 14, "#00000000", "#8A6E36", 1)
        for cx in (x + 14, x + wide - 14):
            for cy in (y + 14, y + high - 14):
                self.rivet(cx, cy)
        self.gear(x + wide / 2, y, 15)

    def rivet(self, x, y):
        self.ui.circle((x, self.high - y), 3, BRASS, 1, BRASS)

    def gear(self, x, y, radius):
        """A small cog astride the top edge."""
        outline = []
        for i in range(40):
            r = radius if i % 4 < 2 else radius * 0.76
            a = math.tau * i / 40
            outline.append((x + r * math.cos(a), self.high - y + r * math.sin(a)))
        self.ui.polygon(outline, "#6E5526", BRASS, 1.5)
        self.ui.circle((x, self.high - y), radius * 0.34, BRASS, 1.5, "#1D1712")

    def text(self, text, x, y, color=INK, size=1.):
        self.ui.label(text, (x, self.high - y), color, size, "center")

    def button(self, label, x, y, wide, high, chosen, icon):
        """True when it is clicked."""
        over = self.over(x, y, wide, high)
        middle = self.high - y - high / 2
        self.ui.sprite(art.BUTTON_LIT if over or chosen else art.BUTTON, (x + wide / 2, middle), width=wide,
                       height=high)
        art.icon(self.ui, icon, (x + 48, middle), high * 0.72)
        self.text(label, x + wide / 2 + 12, y + high / 2, INK, 1.15)
        return over and self.clicked
