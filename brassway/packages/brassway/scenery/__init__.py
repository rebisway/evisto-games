"""The Canal station after the reference picture: visuals only, the colliders are those of sim/level.py."""
from ..render.geometry import Builder
from .factory import factory
from .rooms import rooms
from .shell import shell
from .station import station
from .town import town
from .tower import lift_tower
from .train import locomotive
from .walls import walls


def build(coarse=False):
    """`coarse`: the lighter twin which casts the shadows."""
    builder = Builder(coarse=coarse)
    for part in (shell, station, locomotive, lift_tower, factory, walls, town, rooms):
        part(builder)
    return builder
