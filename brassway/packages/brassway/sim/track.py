"""Rail graph: edges are cubic splines between named nodes, some nodes are switches.

Pure data and geometry: the state of the switches and joints is given by the caller. Distances are metres along the rails.
"""
import math
from bisect import bisect_right
from dataclasses import dataclass

from .level import LANDING, LIFT_BAY

SAMPLES = 64            # straight pieces approximating one spline
CLEAR = 0.8             # an axle closer than this to a switch is on its blades


class Edge:
    """A cubic Bezier from node `start` (s = 0) to node `end` (s = length)."""

    def __init__(self, id, start, end, controls):
        self.id, self.start, self.end = id, start, end
        self.points = [self._bezier(controls, i / SAMPLES) for i in range(SAMPLES + 1)]
        self.marks = [0.]           # distance of each sample from the start
        for a, b in zip(self.points, self.points[1:]):
            self.marks.append(self.marks[-1] + math.dist(a, b))
        self.length = self.marks[-1]

    @staticmethod
    def _bezier(controls, t):
        u = 1 - t
        weights = (u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t)
        return tuple(sum(w * p[i] for w, p in zip(weights, controls)) for i in range(3))

    def pose(self, s):
        """Position and heading at `s`; heading 0 looks at +z, positive turns towards +x."""
        s = min(self.length, max(0., s))
        i = min(SAMPLES - 1, max(0, bisect_right(self.marks, s) - 1))
        a, b = self.points[i], self.points[i + 1]
        share = (s - self.marks[i]) / (self.marks[i + 1] - self.marks[i])
        return tuple(p + (q - p) * share for p, q in zip(a, b)), math.atan2(b[0] - a[0], b[2] - a[2])


def straight(id, start, end, a, b):
    thirds = [tuple(p + (q - p) * k / 3 for p, q in zip(a, b)) for k in range(4)]
    return Edge(id, start, end, thirds)


@dataclass(frozen=True)
class Location:
    """A point of the rails and the direction there of whatever stands on it."""
    edge: str
    s: float
    sense: int = 1          # 1 when its front looks towards increasing s


class Track:
    def __init__(self, edges, switches=None, joints=()):
        """`switches` maps a node to (stem edge, {setting: branch edge}), the first setting being the initial one.

        `joints` are nodes whose rails only meet when the settings say so, such as the sills of a lift.
        """
        self.edges = {e.id: e for e in edges}
        self.switches = dict(switches or {})
        self.joints = frozenset(joints)
        self.nodes = {}             # node -> [(edge id, 0 for its start or 1 for its end)]
        for e in edges:
            self.nodes.setdefault(e.start, []).append((e.id, 0))
            self.nodes.setdefault(e.end, []).append((e.id, 1))
        for node, ends in self.nodes.items():
            if len(ends) > (3 if node in self.switches else 2):
                raise ValueError(f"too many edges at node {node!r}")

    def initial(self):
        return {node: next(iter(branches)) for node, (_, branches) in self.switches.items()}

    def pose(self, location):
        return self.edges[location.edge].pose(location.s)

    def dead_ends(self):
        """(edge, s) of every buffer."""
        for ends in self.nodes.values():
            if len(ends) == 1:
                edge, end = ends[0]
                yield self.edges[edge], end * self.edges[edge].length

    def _onward(self, edge, end, settings):
        """What follows end `end` of `edge`: ((edge, end), None), or (None, why nothing does)."""
        node = (edge.start, edge.end)[end]
        if node in self.joints and not settings.get(node):
            return None, "joint"
        others = [other for other in self.nodes[node] if other != (edge.id, end)]
        if node in self.switches:
            stem, branches = self.switches[node]
            chosen = branches[settings[node]]
            if edge.id == stem:
                others = [o for o in others if o[0] == chosen]
            elif edge.id == chosen:
                others = [o for o in others if o[0] == stem]
            else:
                return None, "switch"       # trailing into a switch set against
        return (others[0], None) if others else (None, "buffer")

    def advance(self, location, distance, settings, margin=0.):
        """Moves `location` by `distance`, positive towards its front.

        Returns (location, distance moved, None or "buffer", "joint" or "switch"). It stops `margin` short of
        a buffer or an open joint, and clear of the blades of a switch set against it.
        """
        if not distance:
            return location, 0., None
        way = 1 if distance > 0 else -1
        edge, s, sense = self.edges[location.edge], location.s, location.sense
        left = abs(distance)
        while True:
            along = sense * way                     # direction of travel on this edge
            end = 1 if along > 0 else 0
            room = edge.length - s if end else s
            onward, why = self._onward(edge, end, settings)
            if onward is None:
                stop = max(0., room - (CLEAR if why == "switch" else margin))
                if left > stop + 1e-9:
                    return Location(edge.id, s + along * stop, sense), way * (abs(distance) - left + stop), why
            if left <= room or onward is None:
                return Location(edge.id, s + along * left, sense), distance, None
            left -= room
            edge = self.edges[onward[0]]
            s = onward[1] * edge.length
            sense = (-1 if onward[1] else 1) * way

    def to_node(self, location, node):
        """Distance from `location` to a node at either end of its edge, else None."""
        edge = self.edges[location.edge]
        if edge.start == node:
            return location.s
        return edge.length - location.s if edge.end == node else None

    def occupies(self, node, axles):
        """Whether a vehicle holds the switch at `node`: an axle on its blades, or axles on both sides."""
        near = [self.to_node(a, node) for a in axles]
        if any(d is not None and d < CLEAR - 1e-6 for d in near):
            return True
        return None not in near and len({a.edge for a in axles}) > 1


# The Canal station yard: the main line runs into the goods lift and goes on at the high landing,
# a siding turns into the factory. The edge "deck" belongs to the platform: its heights are relative to it.
POINTS = (0., 0., 8.)
SILL = (0., 0., LIFT_BAY[2])    # where the rails of the lift platform begin
HEAD = (0., 0., LIFT_BAY[3])    # and where they end
GATE = (7., 0., 17.)

CANAL = Track(
    (straight("south", "south_buffer", "points", (0., 0., 1.5), POINTS),
     straight("north", "points", "sill", POINTS, SILL),
     straight("deck", "sill", "head", SILL, HEAD),
     straight("high", "head", "high_buffer", (0., LANDING, LIFT_BAY[3]), (0., LANDING, 38.)),
     Edge("curve", "points", "gate", (POINTS, (0., 0., 13.), (2.5, 0., 17.), GATE)),
     straight("factory", "gate", "factory_buffer", GATE, (10.8, 0., 17.))),
    {"points": ("south", {"main": "north", "branch": "curve"})},
    ("sill", "head"))
