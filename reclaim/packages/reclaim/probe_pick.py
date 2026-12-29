"""Calcul expérimental d'un rayon de caméra vers un sol plat, en coordonnées normalisées."""
import math


def _unit(v):
    length = math.sqrt(sum(x * x for x in v))
    if length == 0:
        raise ValueError("vecteur nul")
    return tuple(x / length for x in v)


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def ground_cell(eye, target, x, y, aspect=1.0, fov=45.0):
    """x et y entre -1 et 1, y vers le haut ; retourne la cellule ou None."""
    forward = _unit(tuple(b-a for a, b in zip(eye, target)))
    right = _unit((forward[2], 0, -forward[0])) if abs(forward[0]) + abs(forward[2]) >= 1e-5 else (1, 0, 0)
    up = _cross(forward, right)
    factor = math.tan(math.radians(fov) / 2)
    direction = tuple(forward[i] + factor * (x * aspect * right[i] + y * up[i]) for i in range(3))
    if direction[1] >= 0:
        return None
    distance = -eye[1] / direction[1]
    if distance < 0:
        return None
    return (math.floor(eye[0] + distance * direction[0]),
            math.floor(eye[2] + distance * direction[2]))
