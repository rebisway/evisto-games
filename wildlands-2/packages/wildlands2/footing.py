"""The player among the bodies of the physics: crates carry or stop the player, and the platform of a lift takes them up.

The blocks still decide where one can walk: a body only adds a floor above them, or an obstacle.
"""

import math

STEP, RISING = .3, .1        # height climbed when walking, and in the air
TALL = 1.7
EDGE = .15                   # the feet hold this far beyond the edge
THICK = .24                  # less than the cylinder of bodies.py: a crate which can move is pushed before it stops the player


def bodies(session):
    return session.motion.bodies.solids


def floor(session):
    """Height above the blocks of the body under the feet, or 0."""
    x, y, z = session.position
    controls = session.controls
    feet = controls.lift+(RISING if controls.airborne or controls.speed_up > 0 else STEP)
    return max((at[1]+half[1]-y for at, half in bodies(session)
                if abs(x-at[0]) < half[0]+EDGE and abs(z-at[2]) < half[2]+EDGE and 0 < at[1]+half[1]-y <= feet), default=0.)


def stop(session, start):
    """Keep the player out of the bodies met since `start`."""
    controls = session.controls
    # In the air, the feet keep their height when the ground under them changes.
    if controls.airborne and not getattr(session, "swimming", False):
        controls.lift = max(controls.floor, controls.lift+start[1]-session.position[1])
    for at, half in bodies(session):
        x, y, z = session.position
        feet = y+controls.lift
        if at[1]+half[1] <= feet+STEP or at[1]-half[1] >= feet+TALL:
            continue
        dx, dz = x-at[0], z-at[2]
        gaps = half[0]+THICK-abs(dx), half[2]+THICK-abs(dz)
        if min(gaps) <= 0:
            continue
        if gaps[0] < gaps[1]:
            x += math.copysign(gaps[0], dx)
        else:
            z += math.copysign(gaps[1], dz)
        height = session.campaign.walk(x, y, z)
        if height == y:
            session.position = [x, y, z]
