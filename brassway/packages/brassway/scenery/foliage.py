"""Crown of a tree: boughs and clusters of small leaves."""
from ..render.geometry import LEAVES, PLANKS

GREENS = ("#8A8A2E", "#B8952C", "#6C7C2C", "#C27A28")
CLUSTERS, LEAVES_EACH = 24, 70


def foliage(b, random, centre):
    x, y, z = centre
    for i in range(CLUSTERS):
        at = x + random.uniform(-2., 2.), y + random.uniform(-1.2, 1.4), z + random.uniform(-2., 2.)
        if i % 3 == 0:
            b.beam((x, y - 1.6, z), at, 0.07, PLANKS, "#4E3524")
        green = random.choice(GREENS)
        for _ in range(LEAVES_EACH):
            cx, cy, cz = (c + random.gauss(0., 0.28) for c in at)
            u = [random.uniform(-0.13, 0.13) for _ in range(3)]
            v = [random.uniform(-0.07, 0.07) for _ in range(3)]
            b.quad(((cx - u[0], cy - u[1], cz - u[2]), (cx - v[0], cy - v[1], cz - v[2]),
                    (cx + u[0], cy + u[1], cz + u[2]), (cx + v[0], cy + v[1], cz + v[2])), LEAVES, green)
