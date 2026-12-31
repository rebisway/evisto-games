"""Données initiales du prototype et état logique de la scène."""
from dataclasses import dataclass, field
from importlib.resources import files
import json

from .clock import MINUTES_PER_TICK, Clock
from .journal import EVERY, Journal
from .missions import Missions
from .opening import Opening
from .settlement import Settlement
from .terrain import Terrain, quarry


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


def load_scene():
    return Scene(**json.loads(files("mendlands").joinpath("scene.json").read_text(encoding="utf-8")))


@dataclass
class World:
    scene: Scene = field(default_factory=load_scene)
    clock: Clock = field(default_factory=lambda: Clock(tick=FIRST_MINUTE // MINUTES_PER_TICK))
    terrain: Terrain = field(init=False)
    settlement: Settlement = field(init=False)
    missions: Missions = field(init=False)
    opening: Opening = field(default_factory=Opening)
    journal: Journal = field(default_factory=Journal)

    def __post_init__(self):
        self.terrain = quarry(self.scene.cells_per_side, self.scene.cell_m, self.scene.seed)
        self.settlement = Settlement(self.terrain, self.scene.seed)
        self.settlement.minutes = self.clock.minutes
        self.missions = Missions(self.settlement)

    def advance(self, seconds):
        """Let real time pass, tick by tick whatever the speed of the pictures."""
        first = self.clock.tick + 1
        for n in range(self.clock.advance(seconds)):
            self.settlement.step((first + n) * MINUTES_PER_TICK)
            self.missions.step()
            if (first + n) % EVERY == 0:
                self.journal.watch(self)
