"""The title, shown until the player begins. Its picture comes from tools/make_title.py."""
import math
import time

from .texts import translator
from .toolbar import TEXT, Panel

PICTURE = "assets/title.jpg"
WIDE, HIGH = 1680., 924.            # units of the picture


class Title(Panel):
    def __init__(self):
        super().__init__()
        self.shown = True

    def draw(self, ui):
        """Whether the title is still there."""
        if not self.shown:
            return False
        ui.capture_keys(keys=["space", "enter"])
        self.begin(ui, WIDE, HIGH)
        ui.sprite(PICTURE, (WIDE / 2, HIGH / 2), width=WIDE, height=HIGH)
        label = translator(ui.lang)("begin")
        half = 7.5 * len(label) + 30
        over = self.over(WIDE / 2 - half, HIGH - 106, 2 * half, 52)
        self.box(WIDE / 2 - half, HIGH - 106, 2 * half, 52, "#5E4A26" if over else "#1B2A33", "#FFC84A" if over or math.sin(3 * time.perf_counter()) > 0 else "#B8923A")
        self.text(label, WIDE / 2, HIGH - 80, TEXT, 1.4, "center")
        self.shown = not (self.clicked or ui.key("space") or ui.key("enter"))
        self.end()
        return True
