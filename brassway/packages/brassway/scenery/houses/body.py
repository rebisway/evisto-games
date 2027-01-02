"""Walls of a house, its corner stones, string courses and cornice."""
from ...render.geometry import ASHLAR, BRICK
from ..facing import Facing
from ..palette import PALE_STONE


def body(b, middle, along, out, high, colour):
    """Draws the walls and returns the frame of the front one."""
    x, z = middle
    dx, dz = (5.4, 4.) if along[0] else (4., 5.4)
    material = BRICK if colour[1] in "89" else ASHLAR
    b.box((x - dx / 2, 0, z - dz / 2), (x + dx / 2, high, z + dz / 2), material, colour, skip=("bottom",))
    facing = Facing((x + out[0] * dx / 2 - along[0] * 2.7, 0., z + out[1] * dz / 2 - along[1] * 2.7), along, out)
    v, i = 2.9, 0
    while v < high - 0.4:                           # quoins, long and short in turn
        for u, way in ((0., 1), (5.4, -1)):
            length = 0.46 if i % 2 else 0.3
            a, c = sorted((u, u + way * length))
            facing.block(b, a, c, v, v + 0.3, 0., 0.06, ASHLAR, "#C4B498", 0)
        v, i = v + 0.34, i + 1
    for level in (2.7, high - 2.5):
        facing.block(b, -0.08, 5.48, level, level + 0.16, 0., 0.14, ASHLAR, PALE_STONE, 0.05)
    facing.block(b, -0.16, 5.56, high - 0.1, high + 0.12, -0.05, 0.28, ASHLAR, "#C4B498", 0.08)
    for k in range(12):                             # modillions under the cornice
        u = 0.15 + 0.46 * k
        facing.block(b, u, u + 0.12, high - 0.28, high - 0.1, 0., 0.18, ASHLAR, PALE_STONE, 0)
    return facing
