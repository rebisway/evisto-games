"""The slow camera over the station behind the title."""
import math


def camera(time):
    """(eye, target) at `time`, in seconds."""
    sway = math.sin(time * 0.12)
    return (0.9 + 2.2 * sway, 2.4 + 0.3 * math.sin(time * 0.07), 7.5), (-0.4 * sway, 3.2, 24.)
