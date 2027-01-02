"""What the people of a land left in writing: found in the ruins, read in the window of the papers."""

WHERE = {"office": ("notice", "letter"), "workshop": ("logbook", "drawing"), "truck": ("receipt",), "wagon": ("carving",), "foundry": ("ledger",), "machine_hall": ("roster",), "school": ("lesson",), "forge": ("order",)}     # by kind of ruin
PAPERS = tuple(paper for papers in WHERE.values() for paper in papers)


class Papers:
    kind = "papers"             # name of their window, see Game.windows

    def __init__(self):
        self.found = []         # the last one at the end
        self.read = set()

    def find(self, kind):
        """The papers of a ruin which has been searched."""
        self.found += [paper for paper in WHERE.get(kind, ()) if paper not in self.found]

    @property
    def unread(self):
        return len(self.found) - len(self.read)

    def pack(self):
        return [self.found, sorted(self.read)]

    def restore(self, saved):
        found, read = saved
        if not {*found, *read} <= set(PAPERS):
            raise ValueError("Unknown paper")
        self.found, self.read = list(found), set(read)
