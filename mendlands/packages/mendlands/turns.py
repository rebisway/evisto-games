"""Turns in space, as unit quaternions (x, y, z, w)."""
import math


def product(a, b):
    """Turn b, then a, as unit quaternions."""
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def moved(q, v):
    x, y, z, _ = product(product(q, (*v, 0)), (-q[0], -q[1], -q[2], q[3]))
    return x, y, z


def yaw(angle):
    return 0., math.sin(angle / 2), 0., math.cos(angle / 2)


def pitch(angle):
    return math.sin(angle / 2), 0., 0., math.cos(angle / 2)
