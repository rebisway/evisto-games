"""Places shared by the parts of the station, in metres."""
WALL = -8.0                                         # x of the facade, which looks towards +x
POSTS_X = -5.22
POSTS = (6.28, 10.68, 15.08, 19.48, 23.68)          # z of the columns, as their colliders
RIBS = tuple(6.15 + 2.55 * i for i in range(8))
EDGE = -4.45                                        # x of the front of the canopy
UP = (0., 1., 0.)
