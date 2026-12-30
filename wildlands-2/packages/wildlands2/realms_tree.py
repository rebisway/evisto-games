"""The world tree which grows from the reunited Heart: trunk, branches, crown, and a fruit for each essence."""

import math

from .finale import cuboid
from .realms import ESSENCE, PALELEAF, SITES, UNITY
from .realms_models import orb
from .staging import random
from .voxels import CANOPY, TRUNK

TOP = 40.


def limb(vertices, points, start, end, material=TRUNK, step=.62):
    """Chain of boxes along a broken line, from one thickness to another."""
    total = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    done = 0.
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        count = max(1, round(length/max(.7, step*max(end, start*(1-done/total)))))
        for index in range(count):
            share = index/count
            size = start+(end-start)*(done+share*length)/total
            at = tuple(p+(q-p)*share for p, q in zip(a, b))
            cuboid(vertices, at, (size, size, size), material)
        done += length


def world_tree(vertices):
    # Trunk made of strands which wind around each other.
    for strand in range(6):
        turn = math.tau*strand/6
        points = []
        for level in range(13):
            share = level/12
            reach = 2.3*(1-share)**1.6+.9+1.4*max(0., share-.75)
            points.append((reach*math.sin(turn+share*3.4), share*TOP*.72, reach*math.cos(turn+share*3.4)))
        limb(vertices, points, 2.5, 1.5)
        # Roots towards the realms, arched above the platform.
        angle = turn+.35
        bend = [(math.sin(angle+.05*way)*away, height, math.cos(angle+.05*way)*away)
                for way, (away, height) in enumerate(((2., 5.), (5.5, 6.2), (11., 6.8), (16., 4.), (20.5, .2), (27., -.6)))]
        limb(vertices, bend, 1.9, .7)
    fruits = []
    for branch in range(9):
        site = SITES[branch]
        angle = math.atan2(site[0]-UNITY[0], site[1]-UNITY[1])
        high, long = TOP*(.58+.05*(branch % 4)), 17+3*(branch % 3)
        points = [(math.sin(angle+.12*way)*long*share, high+rise, math.cos(angle+.12*way)*long*share)
                  for way, (share, rise) in enumerate(((.04, -3.), (.3, 3.), (.65, 6.), (1., 6.5)))]
        limb(vertices, points, 1.5, .5)
        for leaf in range(11):
            a, b, c = (random(branch*17+leaf*3.1+axis) for axis in range(3))
            along = points[2 if leaf < 5 else 3]
            size = 3.4+3.*a
            cuboid(vertices, (along[0]+9*(a-.5), along[1]+1.2+4*(b-.4), along[2]+9*(c-.5)), (size, size*.42, size),
                   CANOPY if leaf % 4 else PALELEAF)
        fruits.append((points[3][0], points[3][1]-3.4, points[3][2]))
    for leaf in range(34):
        a, b, c = (random(leaf*7.3+axis*1.9) for axis in range(3))
        reach, size = 13*math.sqrt(a), 4.4+3.*c
        cuboid(vertices, (reach*math.sin(math.tau*b), TOP*.94+9*(1-reach/14)*c+2, reach*math.cos(math.tau*b)),
               (size, size*.45, size), CANOPY if leaf % 5 else PALELEAF)
    for index, (x, y, z) in enumerate(fruits):
        first = len(vertices)
        orb(ESSENCE+index)(vertices)
        for vertex in range(first, len(vertices), 8):
            vertices[vertex] += x
            vertices[vertex+1] += y
            vertices[vertex+2] += z
        cuboid(vertices, (x, y+2.2, z), (.12, 2.6, .12), TRUNK)
