"""Données initiales du prototype et état logique de la scène."""
from dataclasses import dataclass, field
from importlib.resources import files
import json

from .clock import Clock
from .terrain import Terrain, quarry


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
    return Scene(**json.loads(files("reclaim").joinpath("scene.json").read_text(encoding="utf-8")))


@dataclass
class World:
    scene: Scene = field(default_factory=load_scene)
    clock: Clock = field(default_factory=Clock)
    terrain: Terrain = field(init=False)

    def __post_init__(self):
        self.terrain = quarry(self.scene.cells_per_side, self.scene.cell_m, self.scene.seed)
