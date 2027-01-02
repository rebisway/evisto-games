"""The state of a game: its land, its clock, its inhabitants and its missions."""
from dataclasses import dataclass, field
from importlib.resources import files
import json

from .clock import MINUTES_PER_TICK, Clock
from .journal import EVERY, Journal
from .land import LANDS, enter, here
from .landfill import landfill
from .missions import Missions
from .opening import Opening
from .scars import scars
from .settlement import Settlement
from .terrain import Terrain, quarry
from .vale import vale
from .valley import valley
from .works import works


FIRST_MINUTE = 8 * 60       # the game begins in the morning, when work starts


@dataclass(frozen=True)
class Scene:
    id: str
    seed: int
    size_m: int
    cells_per_side: int

    @property
    def cell_m(self):
        return self.size_m / self.cells_per_side


RELIEFS = {"quarry": quarry, "forest": valley, "works": works, "landfill": landfill, "vale": vale, "scars": scars}


def load_scene():
    """The land which is played, see land.enter()."""
    return Scene(**{**json.loads(files("mendlands").joinpath("scene.json").read_text(encoding="utf-8")), "id": here.name, "seed": here.SEED})


@dataclass
class World:
    land: str = LANDS[0]
    scene: Scene = field(init=False)
    clock: Clock = field(default_factory=lambda: Clock(tick=FIRST_MINUTE // MINUTES_PER_TICK))
    terrain: Terrain = field(init=False)
    settlement: Settlement = field(init=False)
    missions: Missions = field(init=False)
    opening: Opening = field(default_factory=Opening)
    journal: Journal = field(default_factory=Journal)

    def __post_init__(self):
        enter(self.land)
        self.scene = load_scene()
        self.terrain = RELIEFS[self.land](self.scene.cells_per_side, self.scene.cell_m, self.scene.seed)
        self.settlement = Settlement(self.terrain, self.scene.seed)
        self.settlement.minutes = self.clock.minutes
        self.missions = Missions(self.settlement)
        if self.land != LANDS[0]:       # the gestures are taught in the first land
            self.opening.leave()

    def advance(self, seconds):
        """Let real time pass, tick by tick whatever the speed of the pictures."""
        first = self.clock.tick + 1
        for n in range(self.clock.advance(seconds)):
            self.settlement.step((first + n) * MINUTES_PER_TICK)
            self.missions.step()
            if (first + n) % EVERY == 0:
                self.journal.watch(self)
