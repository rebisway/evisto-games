"""Shade of the recesses: how much the large volumes of the district close the view of the sky."""
from ...sim.level import BOXES

SOLID = ("station", "station_roof", "factory_front", "high_shed", "bound", "platform")
LEFT_OUT = ("station_window", "station_sign", "station_door")
# Roofs and decks of the scenery that are not colliders
DRAWN = (((-8.0, 4.5, 6.0), (-4.6, 4.75, 24.0)), ((-2.7, 4.12, 27.55), (5.95, 4.5, 27.95)))


def volumes():
    """Centre and half size of every occluder."""
    found = [(b.low, b.high) for b in BOXES if b.id.startswith(SOLID) and not b.id.startswith(LEFT_OUT)]
    for low, high in (*found, *DRAWN):
        yield (tuple((a + c) / 2 for a, c in zip(low, high)), tuple((c - a) / 2 for a, c in zip(low, high)))


def _vectors(values):
    return ", ".join("vec3(%.3f, %.3f, %.3f)" % v for v in values)


_BOXES = list(volumes())
CODE = """
const int VOLUMES = %d;
const vec3 CENTRE[VOLUMES] = vec3[VOLUMES](%s);
const vec3 HALF[VOLUMES] = vec3[VOLUMES](%s);

// 1 in the open, towards 0 in a corner: the free space found a little way along the normal
float openness(vec3 position, vec3 n)
{
    vec3 near = position + n * 0.35, far = position + n * 1.3;
    float a = 1.0, b = 1.0;
    for (int i = 0; i < VOLUMES; i++) {
        a = min(a, length(max(abs(near - CENTRE[i]) - HALF[i], 0.0)) / 0.35);
        b = min(b, length(max(abs(far - CENTRE[i]) - HALF[i], 0.0)) / 1.3);
    }
    return 0.6 * a + 0.4 * b;
}
""" % (len(_BOXES), _vectors(c for c, _ in _BOXES), _vectors(h for _, h in _BOXES))
