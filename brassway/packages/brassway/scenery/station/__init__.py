"""The Canal station on the west side: visuals only, the colliders are those of sim/level.py."""
from .canopy import canopy
from .clock import clock
from .columns import columns
from .facade import facade
from .furniture import furniture
from .signboards import signboards


def station(b):
    for part in (facade, columns, canopy, clock, signboards, furniture):
        part(b)
