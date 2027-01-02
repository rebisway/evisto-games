"""The inhabitants, their tools and what they carry."""
from dataclasses import dataclass, field

from .clock import MINUTES_PER_TICK
from .debris import LOOSE

NAMES = "Maya", "Noé", "Inès", "Omar", "Lina", "Paul", "Aïcha", "Hugo", "Zoé"      # the founders, then those who come
MOST = len(NAMES)                       # inhabitants
WALK = 100 / 60 * MINUTES_PER_TICK      # metres in a tick
CARRY = 20                              # kg on the back of a walker
BARROW = 60                             # kg in a wheelbarrow
# kg collected or taken apart in an hour, or effort of planting.py, and what for
TOOLS = {"tongs": (18, ("mixed_waste", "scrap_metal")), "rake": (35, ("mixed_waste", "scrap_metal")),
         "hammer": (25, ("scrap_wood", "ruin", "build")), "saw": (35, ("scrap_wood", "ruin", "build", "fell")),
         "spade": (20, ("plant", "dig", *LOOSE)), "pickaxe": (24, ("dig", *LOOSE))}
TO_MAKE = "pickaxe",                     # which the founders do not bring: made at the workshop
HANDS = 80                              # kg sorted in an hour, without a tool


@dataclass
class Agent:
    id: int
    name: str
    x: float
    z: float
    heading: float = 0.
    state: str = "rest"         # see record.STATES
    route: object = None
    along: float = 0.           # metres done on the route, now and a tick ago
    before: float = 0.
    goal: tuple = None
    item: object = None
    stock: object = None        # the place where the load goes
    tool: str | None = None     # its own until it is brought back
    barrow: bool = False        # pushes a wheelbarrow
    ready: bool = False         # the tool is in the hand, not at the camp any more
    done: float = 0.            # kg of the item already gathered
    thirst: float = 0.          # m³, see drinking.py
    hunger: int = 0             # meals missed, see meals.py
    load: dict = field(default_factory=dict)

    @property
    def limit(self):
        """Most kg this person can bring back."""
        return BARROW if self.barrow else CARRY

    @property
    def carried(self):
        return sum(self.load.values())

    def place(self, part):
        """(x, z, heading) between the last tick (0) and this one (1)."""
        if self.route:
            return self.route.at(self.before + (self.along - self.before) * part)
        return self.x, self.z, self.heading
