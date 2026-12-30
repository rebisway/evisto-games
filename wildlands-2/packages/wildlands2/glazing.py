"""Water, glass and balls of light which let see what is behind.

A mesh sent to the graphics card is parted in two: its solid faces, and its clear ones, which are drawn after everything else.
The shader finds the opacity of a draw in param[1].a: 1 for the solid ones, less for the clear ones.
"""

from array import array

from .drowned import BUBBLE
from .voxels import FLUID, GLASS
from .wind import GLOW
from .world import WATER

CLEAR = {FLUID, GLASS, BUBBLE, GLOW}
TRIANGLE = 24                # numbers of three vertices
PANES = {}                   # handle -> handle of its clear faces, or itself when it has no others


def clear(vertices, start):
    """Whether a triangle is clear. Water in small pieces is only the colour of a sign."""
    material = vertices[start+6]
    return material in CLEAR or material == WATER and vertices[start+4] > .9 and max(
        abs(vertices[start+8*a]-vertices[start+8*b]) for a, b in ((0, 1), (1, 2), (0, 2))) > .9


def parted(vertices):
    """Solid and clear vertices of a mesh."""
    if not isinstance(vertices, array) or not {WATER, *CLEAR} & set(vertices[6::8]):
        return vertices, None
    parts = array("f"), array("f")
    for start in range(0, len(vertices), TRIANGLE):
        parts[clear(vertices, start)].extend(vertices[start:start+TRIANGLE])
    return parts if parts[1] else (vertices, None)


def layered(draws):
    """The draws, with those of the clear faces."""
    result = []
    for draw in draws:
        handle = draw.get("mesh") if isinstance(draw, dict) else draw
        pane = PANES.get(handle)
        if pane != handle or handle is None:
            result.append(draw)
        if pane is not None:
            draw = draw if isinstance(draw, dict) else {"mesh": draw}
            shown = draw.get("color", "#ffffff")
            result.append({**draw, "mesh": pane, "blend": True, "color": shown if len(shown) == 9 else shown+"fe"})
    return result
