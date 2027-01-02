"""The Canal station after the reference picture: visuals only, the colliders are those of sim/level.py."""
from ..render.geometry import Builder
from .factory import factory
from .shell import shell
from .station import station
from .town import town
from .tower import lift_tower
from .train import locomotive


def build():
    builder = Builder()
    for part in (shell, station, locomotive, lift_tower, factory, town):
        part(builder)
    return builder
