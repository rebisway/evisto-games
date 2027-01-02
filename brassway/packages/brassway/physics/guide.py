"""The guide: a cloth pennant in the wind, carried over the next objective."""
import math

NAME = "guide"
WIDE, HIGH = 0.6, 0.5
HEIGHT = 3.0                    # of its top edge above the objective
SPEED = 9.                      # m/s on its way to the next one
CLEAR = 8.                      # height it travels at when far, above the roofs of the platform


def move(ui, world, goal, at, dt):
    """Carries the top edge of the pennant from `at` towards its place over `goal`; returns where it is.

    It is made once, then only moved: without a goal it stays where it was.
    """
    if not goal:
        return at
    x, y, z = goal
    y += HEIGHT
    if at is None or ui.physics_points(world, NAME) is None:
        ui.physics_cloth(world, NAME, WIDE, HIGH, (x, y - HIGH / 2, z), pins="top", mass=0.2, grid=(8, 6),
                         stiffness=0.1)
        return x, y, z
    ax, ay, az = at
    away = math.hypot(x - ax, z - az)
    # Up and over on a long way, then down onto the objective
    height = max(y, CLEAR) if away > 1.5 else y
    way = x - ax, height - ay, z - az
    length = math.hypot(*way)
    if length < 1e-3:
        return at
    share = min(1., SPEED * dt / length)
    new = ax + way[0] * share, ay + way[1] * share, az + way[2] * share
    points = ui.physics_points(world, NAME)
    columns = 8 if len(points) == 8 * 6 * 3 else 9      # the top row comes first
    for i in range(columns):
        ui.physics_pin(world, NAME, i, (new[0] + WIDE * (i / (columns - 1) - 0.5), new[1], new[2]))
    return new
