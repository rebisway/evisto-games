"""The window of the journal: the photograph of a moment, the list of all of them, and the way back to the same point of view."""
import math

from .photos import HIGH as TALL, WIDE as LONG, opened
from .toolbar import EDGE, PALE, TEXT
from .window import MARGIN, WIDE, Window

ROWS = 10                   # moments in a page
ROW = 26.
PICTURE = WIDE - 2 * MARGIN


class JournalWindow(Window):
    title, key = "journal", "5"

    def __init__(self):
        super().__init__()
        self.shown = None           # name of a moment, else the last one
        self.held = self.colors = None      # the photograph on show, as ui.cells takes it
        self.page = None            # else the one of the last moment

    def fill(self, tr, game, journal):
        entries, photos = journal.entries, game.photos.taken
        number = next((n for n, (name, *_) in enumerate(entries) if name == self.shown), len(entries) - 1)
        name, minutes, view = entries[number]
        y, high = 56, PICTURE * TALL / LONG
        self.box(MARGIN - 3, y - 3, PICTURE + 6, high + 6, "#E9E3D3")
        if name in photos:
            if self.held is not photos[name]:
                self.held, self.colors = photos[name], opened(photos[name])
            self.ui.cells(self.colors[1], LONG, self.colors[0], low=(MARGIN, self.high - y - high), high=(WIDE - MARGIN, self.high - y))
        else:
            self.box(MARGIN, y, PICTURE, high, "#2C363C")
            self.text(tr("no_photo"), WIDE / 2, y + high / 2, PALE, .85, "center")
        y += high + 16
        self.text(tr("on_day", minutes // 1440 + 1) + tr("moment_" + name), MARGIN - 8, y, EDGE, .95)
        self.text(tr("moment_" + name + "_more"), MARGIN - 8, y + 21, TEXT, .78)
        y += 36
        if self.words(tr("same_view"), MARGIN - 3, y):
            game.stand(*view)
        self.text(tr("same_view_help"), WIDE - 8, y + 14, PALE, .7, "left")
        self.list(tr, entries, number, y + 36)

    def list(self, tr, entries, number, y):
        pages = max(1, math.ceil(len(entries) / ROWS))
        page = min(pages - 1, number // ROWS if self.page is None else self.page)
        y = self.heading(tr("all_moments", len(entries)), y, "")
        for step, x in ((-1, WIDE - 68), (1, WIDE - 40)):
            if self.button("up" if step < 0 else "down", tr("page", page + 1, pages), x, y - 32, 24, dim=not 0 <= page + step < pages) and 0 <= page + step < pages:
                self.page = page + step
        for n in range(page * ROWS, min(len(entries), (page + 1) * ROWS)):
            name, minutes, _ = entries[n]
            over = self.over(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, ROW - 2)
            if over or n == number:
                self.box(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, ROW - 2, "#3D4B53" if over else "#2C363C")
            self.text(tr("moment_" + name), MARGIN, y + ROW / 2 - 1, TEXT, .85)
            self.text(tr("day_only", minutes // 1440 + 1), WIDE - MARGIN, y + ROW / 2 - 1, PALE, .78, "left")
            if over and self.clicked:
                self.shown = name
            y += ROW
