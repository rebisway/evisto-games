"""The window of the papers found in the ruins: their list, and the one which is read."""
import textwrap

from .land import here
from .papers import WHERE
from .toolbar import EDGE, PALE
from .window import MARGIN, WIDE, Window

LINE = 58                   # letters in a line
INK, FADED, SHEET = "#3A2E22", "#8A7860", "#E3D8BE"


class PapersWindow(Window):
    title, key = "papers", "7"

    def __init__(self):
        super().__init__()
        self.shown = None           # else the last one which was found

    def fill(self, tr, game, papers):
        y = self.heading(tr("papers_found", len(papers.found), sum(len(WHERE.get(kind, ())) for kind in {ruin.kind for ruin in here.RUINS})), 58)
        if not papers.found:
            for line in textwrap.wrap(tr("no_paper"), 66):
                self.text(line, MARGIN - 8, y + 10, PALE, .82)
                y += 21
            return
        for name in papers.found:
            shown = name == (self.shown or papers.found[-1])
            over = self.over(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, 26)
            if over or shown:
                self.box(MARGIN - 6, y, WIDE - 2 * MARGIN + 12, 26, "#3D4B53" if over else "#2C363C")
            self.text(tr("paper_" + name), MARGIN, y + 13, EDGE if name not in papers.read else "#F0F0EC", .88)
            if over and self.clicked:
                self.shown = name
            y += 28
        self.sheet(tr, papers, self.shown if self.shown in papers.found else papers.found[-1], y + 12)

    def sheet(self, tr, papers, name, y):
        papers.read.add(name)
        lines = [line for part in tr(f"paper_{name}_text").split("|") for line in (textwrap.wrap(part, LINE) or [""])]
        high = 62 + 22 * len(lines)
        self.box(MARGIN + 5, y + 6, WIDE - 2 * MARGIN, high, "#11171A")
        self.box(MARGIN, y, WIDE - 2 * MARGIN, high, SHEET)
        self.text(tr("paper_" + name), MARGIN + 8, y + 24, INK, 1.)
        self.box(MARGIN + 16, y + 38, WIDE - 2 * MARGIN - 32, 1, FADED)
        for n, line in enumerate(lines):
            self.text(line, MARGIN + 8, y + 56 + 22 * n, INK, .86)
